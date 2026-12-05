"""Reproduce the published home-0977 alignment chain without running Jass."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

SNAPSHOT_SHA = "e41ad549a2d6d2259b1db03bb384eb98a565ae63c127b1b0b067c3a948df332c"
HISTORICAL_SHA = "e3ed9e2945dd3ff058868968d05343f85cf14ac6565f2180671cc44141768b19"
JASS_COMMIT = "336bb98451a205266d6646c4d801027af4b30294"
FRONTIER_SHA = "16724d0cd8748f3f2980bb210524f246f4838bea871c34cfe0f64a7b9260ce44"
RUN = "pause/jass-20260922/runs/home-0977-l3-pure-turnover1to1-train-v1/20260726T071254Z-336bb984/"
PAIRS = {
    "f2m-common": "source/f2m-common", "f2m-extra": "source/f2m-extra",
    "m2-d8": "source/m2-d8", "f2m.raw": "work/f2m.raw",
    "turnover1to1": "artefacts/turnover1to1", "m2.fit": "work/m2.fit",
}
HEADER = struct.Struct("<4sI")
META = struct.Struct("<QQB")
REPLAY = ("f2m.raw", "turnover1to1", "m2.fit")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unpack_checked(root, obj, output):
    p = root / obj["path"]
    if not p.resolve().is_relative_to(root.resolve()) or p.is_symlink():
        raise ValueError("unsafe object path")
    if p.stat().st_size != obj["stored_bytes"] or sha(p) != obj["stored_sha256"]:
        raise ValueError(f"stored length or hash mismatch: {p}")
    digest = hashlib.sha256()
    size = 0
    with gzip.open(p,"rb") as reader, output.open("xb") as writer:
        while chunk := reader.read(1024 * 1024):
            size += len(chunk)
            if size > obj["uncompressed_bytes"]:
                raise ValueError("uncompressed length exceeds manifest")
            digest.update(chunk)
            writer.write(chunk)
    if size != obj["uncompressed_bytes"] or digest.hexdigest() != obj["uncompressed_sha256"]:
        raise ValueError(f"uncompressed length or hash mismatch: {p}")


def verify_frame(path, magic, size, expected):
    with path.open("rb") as f:
        header = f.read(HEADER.size)
    if (len(header) != HEADER.size or HEADER.unpack(header) != (magic,expected)
            or path.stat().st_size != HEADER.size + size * expected):
        raise ValueError(f"frame mismatch: {path}")


def audit_meta(path, expected):
    verify_frame(path,b"JSM1",META.size,expected)
    games, openings = {}, set()
    changed = set()
    seeded = Counter()
    pref = Counter()
    with path.open("rb") as f:
        f.read(HEADER.size)
        while chunk := f.read(META.size * 65536):
            for game,opening,flag in META.iter_unpack(chunk):
                if flag not in (0,1):
                    raise ValueError(f"invalid seeded byte in {path}")
                if games.setdefault(game,(opening,flag)) != (opening,flag):
                    changed.add(game)
                openings.add(opening)
                seeded[flag] += 1
                pref[game >> 48] += 1
    if sum(seeded.values()) != expected:
        raise ValueError("row count drift")
    return dict(records=expected, distinct_game_ids=len(games), distinct_opening_ids=len(openings),
                game_ids_with_multiple_opening_or_seed_labels=len(changed), seeded=seeded,
                game_id_prefix_rows=pref)


def choose_pair(stem, alias, sources, objects):
    out=[]
    for ext,format in (("jnnw","jnnw"),("jsm","jsm1")):
        keys = [RUN+alias+"."+ext, RUN+alias+"."+ext+".gz"]
        matches = {path for k in keys for path in sources.get(k, [])}
        if len(matches) != 1:
            raise ValueError(f"missing or ambiguous exact stem pairing: {stem} {ext}")
        o = objects[matches.pop()]
        if o["format"] != format:
            raise ValueError(f"wrong manifest format: {stem} {ext}")
        out.append(o)
    if out[0]["record_count"] != out[1]["record_count"]:
        raise ValueError(f"unequal row counts: {stem}")
    return tuple(out)


def require_reproduction(stem, out, checked):
    hashes = [sha(out / f"replayed-{stem}.{ext}") for ext in ("jnnw","jsm")]
    if hashes != checked[stem]["uncompressed_sha256"]:
        raise ValueError(f"pair does not reproduce byte-for-byte: {stem}")
    return hashes


def historical_inventory(snapshot):
    raw = (snapshot / "manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != HISTORICAL_SHA:
        raise ValueError("unexpected historical manifest SHA")
    formats = Counter(o["format"] for o in json.loads(raw)["objects"])
    return dict(sorted(formats.items()))


def audit(snapshot, frontier, out):
    if sha(frontier) != FRONTIER_SHA:
        raise ValueError("unexpected historical replay tool SHA")
    raw = (snapshot/"manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SNAPSHOT_SHA:
        raise ValueError("unexpected snapshot manifest SHA")
    manifest = json.loads(raw)
    objects = {o["path"]:o for o in manifest["objects"]}
    sources = {}
    for s in manifest["sources"]:
        sources.setdefault(s["r2_key"],[]).append(s["object_path"])
    historical = historical_inventory(snapshot.parent / "recovered-2026-06-20")
    out.mkdir(exist_ok=False)
    checked = {}
    for stem,alias in PAIRS.items():
        data,meta = choose_pair(stem, alias, sources, objects)
        n = data["record_count"]
        jnnw,jsm = (out/f"{stem}.{ext}" for ext in ("jnnw","jsm"))
        unpack_checked(snapshot,data,jnnw)
        unpack_checked(snapshot,meta,jsm)
        verify_frame(jnnw,b"JNNW",38,n)
        report = audit_meta(jsm,n)
        checked[stem] = {**report, "manifest_paths":[data["path"],meta["path"]],
                         "uncompressed_sha256":[data["uncompressed_sha256"],meta["uncompressed_sha256"]]}
    def run(stage, stem, *args):
        receipt = out/f"{stem}.replay.json"
        subprocess.run([sys.executable,str(frontier),stage,*map(str,args),
                        "--out-data",str(out/f"replayed-{stem}.jnnw"),
                        "--out-meta",str(out/f"replayed-{stem}.jsm"),
                        "--manifest",str(receipt)],check=True,stdout=subprocess.DEVNULL)
        return json.loads(receipt.read_bytes())
    replayed = {}
    run("merge","f2m.raw","--pair",out/"f2m-common.jnnw",out/"f2m-common.jsm",
        "--pair",out/"f2m-extra.jnnw",out/"f2m-extra.jsm","--renamespace-nested")
    replayed["f2m.raw"] = require_reproduction("f2m.raw",out,checked)
    run("mix","turnover1to1","--source","PARENT",out/"replayed-f2m.raw.jnnw",out/"replayed-f2m.raw.jsm",1,
        "--source","FRESH",out/"m2-d8.jnnw",out/"m2-d8.jsm",1,
        "--target-records",2000000,"--seed",141421,"--namespace-openings")
    replayed["turnover1to1"] = require_reproduction("turnover1to1",out,checked)
    split = run("split","m2.fit","--data",out/"replayed-turnover1to1.jnnw","--meta",
                out/"replayed-turnover1to1.jsm","--holdout-mod",10,"--seed",577215)
    replayed["m2.fit"] = require_reproduction("m2.fit",out,checked)
    return dict(schema="mtdp.r2_jsm1_audit.v1", jass_commit=JASS_COMMIT, snapshot_sha256=SNAPSHOT_SHA,
                frontier_sha256=FRONTIER_SHA, checked_pairs=checked, byte_identical_replays=replayed,
                split=split, rows_with_sidecar_in_non_derived_census=sum(
                    d["records"] for stem,d in checked.items() if stem not in REPLAY),
                historical_manifest_formats=historical, historical_manifest_sha256=HISTORICAL_SHA,
                scope="reproducible row-index lineage; no original game logs or independent trajectories")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot",type=Path)
    p.add_argument("historical_frontier_py",type=Path)
    p.add_argument("empty_new_work_directory",type=Path)
    p.add_argument("output_json",type=Path)
    a=p.parse_args()
    d=audit(a.snapshot.resolve(),a.historical_frontier_py.resolve(),a.empty_new_work_directory.resolve())
    a.output_json.write_text(json.dumps(d,indent=2,sort_keys=True)+"\n")
    print("Validated pairs:",len(d["checked_pairs"]),"reproduced:",len(d["byte_identical_replays"]))


if __name__ == "__main__":
    main()
