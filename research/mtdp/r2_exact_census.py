"""Full-key, disk-partitioned census of the two published positional snapshots."""
import argparse
from collections import Counter, defaultdict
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


def partition(base, temp):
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
    return buckets, sources


def census(base, temp):
    buckets, sources = partition(base, temp)
    result = aggregate(buckets, sources)
    result.update(manifest_sha256=MANIFESTS, declared=30160183, schema="mtdp.full_exact_board_census.v1")
    return result


def top_one_percent(histogram):
    """Sum excess observations over exactly ceil(1% * N) most frequent keys.

    At the cutoff all tied keys contribute the same excess, so selecting part
    of that frequency class does not require saving or ordering the keys.
    """
    distinct = sum(histogram.values())
    top_keys = (distinct + 99) // 100
    remaining = top_keys
    top_excess = 0
    cutoff = None
    selected_at_cutoff = 0
    for multiplicity, count in sorted(histogram.items(), reverse=True):
        if not remaining:
            break
        selected = min(remaining, count)
        top_excess += selected * (multiplicity - 1)
        cutoff, selected_at_cutoff = multiplicity, selected
        remaining -= selected
    excess = sum((multiplicity - 1) * count for multiplicity, count in histogram.items())
    return dict(keys=top_keys, excess=top_excess, cutoff_multiplicity=cutoff,
                keys_at_cutoff=selected_at_cutoff,
                excess_share=top_excess / excess if excess else None)


def aggregate_multiplicities(buckets, sources):
    """Count complete keys after excluding derived sources, one bucket at a time."""
    included = [not s["derived"] for s in sources]
    histogram = Counter()
    by_piece_count = defaultdict(Counter)
    rows_by_source = [0] * len(sources)
    for path in buckets:
        keys = Counter()
        with path.open("rb") as stream:
            while chunk := stream.read(34 * 65536):
                if len(chunk) % 34:
                    raise ValueError("partial bucket row")
                for offset in range(0, len(chunk), 34):
                    source = chunk[offset + 33]
                    if source >= len(included):
                        raise ValueError("unexpected source index")
                    rows_by_source[source] += 1
                    if included[source]:
                        keys[chunk[offset:offset + 33]] += 1
        histogram.update(keys.values())
        for key, multiplicity in keys.items():
            # The first 32 bytes are the four type/colour bitboards;
            # the last byte is side to move and not a piece count.
            pieces = int.from_bytes(key[:32], "little").bit_count()
            by_piece_count[pieces][multiplicity] += 1
    if rows_by_source != [s["accepted"] for s in sources]:
        raise ValueError("bucket source totals mismatch")
    accepted = sum(m * count for m, count in histogram.items())
    if accepted != sum(rows for rows, keep in zip(rows_by_source, included) if keep):
        raise ValueError("histogram observation totals mismatch")
    unique = sum(histogram.values())
    return dict(
        included_sources=sum(included), excluded_sources=len(included) - sum(included),
        excluded_observations=sum(rows for rows, keep in zip(rows_by_source, included) if not keep),
        accepted=accepted, unique=unique, excess=accepted - unique,
        histogram=dict(sorted(histogram.items())),
        histogram_by_piece_count={n: dict(sorted(h.items())) for n, h in sorted(by_piece_count.items())},
        top_one_percent=top_one_percent(histogram),
    )


def multiplicity_census(base, temp):
    buckets, sources = partition(base, temp)
    result = aggregate_multiplicities(buckets, sources)
    reference = (93, 3, 6000000, 24160183, 16185662, 7974521, 161857)
    actual = (result["included_sources"], result["excluded_sources"], result["excluded_observations"],
              result["accepted"], result["unique"], result["excess"], result["top_one_percent"]["keys"])
    if actual != reference:
        raise ValueError(f"multiplicity totals do not reconcile: {actual} != {reference}")
    result.update(manifest_sha256=MANIFESTS, declared=sum(s["rows"] for s in sources),
                  schema="mtdp.r2_exact_multiplicity.v1")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot_root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--multiplicity", action="store_true",
                        help="report exact repeat concentration for the 93 non-derived sources")
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        run = multiplicity_census if args.multiplicity else census
        result = run(args.snapshot_root, Path(work))
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print({k:v for k,v in result.items() if isinstance(v,int)})
