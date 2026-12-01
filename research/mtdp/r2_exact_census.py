"""Full-key, disk-partitioned census of the two published positional snapshots."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib

from . import r2_snapshot_diversity as pilot

MANIFESTS = {
    "2026-11-21": "e41ad549a2d6d2259b1db03bb384eb98a565ae63c127b1b0b067c3a948df332c",
    "recovered-2026-06-20": "e3ed9e2945dd3ff058868968d05343f85cf14ac6565f2180671cc44141768b19",
}
DERIVED = {"15261c89bd6520e1-f2m.raw.jnnw.gz", "9b7db67a87025baf-turnover1to1.jnnw.gz",
           "6ac60a9b3d0ede59-m2.fit.jnnw.gz"}


def aggregate(buckets, sources):
    """Count complete 33-byte keys. CRC only decides which temporary file to read."""
    memberships = Counter()
    for path in buckets:
        keys = {}
        with path.open("rb") as stream:
            while chunk := stream.read(34 * 65536):
                if len(chunk) % 34:
                    raise ValueError("partial bucket row")
                for offset in range(0, len(chunk), 34):
                    key = chunk[offset:offset + 33]
                    source = chunk[offset + 33]
                    keys[key] = keys.get(key, 0) | (1 << source)
        memberships.update(keys.values())
    overlaps = Counter()
    distinct = [0] * len(sources)
    both = shared = only_derived = 0
    historical = sum(1 << i for i,s in enumerate(sources) if s["snapshot"] == "recovered-2026-06-20")
    derived = sum(1 << i for i,s in enumerate(sources) if s["derived"])
    for mask, n in memberships.items():
        members = [i for i in range(len(sources)) if mask & (1 << i)]
        for idx, i in enumerate(members):
            distinct[i] += n
            for j in members[:idx]:
                overlaps[j,i] += n
        if mask & historical and mask & ~historical:
            both += n
        if len(members) > 1:
            shared += n
        if not mask & ~derived:
            only_derived += n
    for s, n in zip(sources, distinct):
        s["unique"] = n
        if n > s["accepted"]:
            raise ValueError("file unique count exceeds accepted")
    unique = sum(memberships.values())
    accepted = sum(s["accepted"] for s in sources)
    return dict(unique=unique, accepted=accepted, excess=accepted-unique,
                shared_between_snapshots=both, shared_between_files=shared,
                unique_without_three_derived=unique-only_derived, unique_only_in_three_derived=only_derived,
                pairwise_intersections=[[i,j,n] for (i,j),n in sorted(overlaps.items())], sources=sources)


def census(base, temp):
    buckets = [temp / str(i) for i in range(128)]
    from contextlib import ExitStack
    sources = []
    with ExitStack() as stack:
        writers = [stack.enter_context(p.open("xb")) for p in buckets]
        for group, sha in MANIFESTS.items():
            root = base / group
            manifest = root / "manifest.json"
            if pilot._digest_file(manifest) != sha:
                raise ValueError("manifest hash mismatch")
            for obj in json.loads(manifest.read_bytes())["objects"]:
                fmt = obj["format"]
                if fmt not in pilot.POSITION_TYPES:
                    continue
                path = pilot._path(root, obj["path"])
                if path.stat().st_size != obj["stored_bytes"] or pilot._digest_file(path) != obj["stored_sha256"]:
                    raise ValueError("stored payload mismatch")
                count = obj["record_count"]
                index = len(sources)
                tag = bytes([index])
                errors = Counter()
                def consume(key, wdl, issue):
                    if issue:
                        errors[issue] += 1
                    else:
                        writers[zlib.crc32(key) % len(writers)].write(key + tag)
                scan = pilot._scan_jnnw if fmt == "jnnw" else pilot._scan_fen
                if scan(path, obj, count, consume) != count:
                    raise ValueError("incomplete traversal")
                sources.append(dict(index=index, snapshot=group, path=obj["path"], rows=count,
                                    accepted=count-sum(errors.values()), rejected=dict(errors),
                                    derived=group == "2026-11-21" and path.name in DERIVED))
    if (len(sources),sum(s["rows"] for s in sources),sum(s["derived"] for s in sources)) != (96,30160183,3):
        raise ValueError("unexpected inventory")
    written = sum(p.stat().st_size for p in buckets)
    if written != 34 * sum(s["accepted"] for s in sources):
        raise ValueError("bucket totals mismatch")
    result = aggregate(buckets, sources)
    result.update(manifest_sha256=MANIFESTS, declared=30160183, schema="mtdp.full_exact_board_census.v1")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        result = census(args.snapshot_root, Path(work))
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print({k:v for k,v in result.items() if isinstance(v,int)})
