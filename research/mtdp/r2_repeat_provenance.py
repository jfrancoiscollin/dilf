"""Audit exact-key recurrence across documented source families, not games."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import tempfile

from . import r2_exact_census as census

FAMILIES = (
    "inputs/t1bis-adj-g1",
    "home-0977",
    "home-1651",
    "historical-ccx33",
    "historical-cpx62",
)
REFERENCE_SHA256 = "e739f98c31f89cb0285bf549695f1807e5eb11ee814a09a3e01b4f3286512aa7"
COUNT_BITS = 25  # 2**25 exceeds the pinned corpus's complete row count.
COUNT_MASK = (1 << COUNT_BITS) - 1


def family(snapshot, path):
    if snapshot == "2026-11-21":
        if path.startswith("inputs/t1bis-adj-g1/"):
            return FAMILIES[0]
        if path.startswith("pause/jass-20260922/runs/home-0977-l3-pure-turnover1to1-train-v1/"):
            return FAMILIES[1]
        if path.startswith("pause/jass-20260922/runs/home-1651-l3-scan-ceiling-selection-v1/"):
            return FAMILIES[2]
    elif snapshot == "recovered-2026-06-20":
        if path.startswith("jobs/results/ccx33-"):
            return FAMILIES[3]
        if path.startswith("jobs/results/cpx62-"):
            return FAMILIES[4]
    raise ValueError(f"unclassified source alias: {snapshot}: {path}")


def map_families(base, sources):
    aliases = defaultdict(set)
    for snapshot, digest in census.MANIFESTS.items():
        raw = (base / snapshot / "manifest.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("manifest hash mismatch")
        field = "r2_key" if snapshot == "2026-11-21" else "historical_repository_path"
        for row in json.loads(raw)["sources"]:
            aliases[snapshot, row["object_path"]].add(row[field])
    answer = []
    for s in sources:
        if s["derived"]:
            answer.append(None)
            continue
        labels = {family(s["snapshot"], p) for p in aliases[s["snapshot"], s["path"]]}
        if len(labels) != 1:
            raise ValueError(f"ambiguous/missing family: {s['path']}: {labels}")
        answer.append(labels.pop())
    return answer


def top_bounds(above, at, at_total, at_selected):
    """Min/max count of one property over all valid selections of tied keys."""
    if not (0 <= at <= at_total and 0 <= at_selected <= at_total):
        raise ValueError("invalid tie cohort")
    return [above + max(0, at_selected - (at_total - at)),
            above + min(at, at_selected)]


def aggregate(buckets, sources, labels, cutoff, at_selected):
    if len(labels) != len(sources) or len(sources) > 256 or cutoff < 1:
        raise ValueError("invalid source labels or cutoff")
    if sum(s["accepted"] for s in sources) > COUNT_MASK:
        raise ValueError("packed count capacity exceeded")
    if any((label is None) != s["derived"] or (label is not None and label not in FAMILIES)
           for s, label in zip(sources, labels)):
        raise ValueError("source map does not match exclusions")
    source_bit = [1 << (i + COUNT_BITS) for i in range(len(sources))]
    masks = {f: sum(bit for label,bit in zip(labels,source_bit) if label == f) for f in FAMILIES}
    hist = Counter()
    cohorts = {c: Counter() for c in ("above_cutoff", "at_cutoff")}
    n_per_file = [0] * len(sources)
    hist_files = {c: Counter() for c in cohorts}
    r2_mask = sum(masks[f] for f in FAMILIES[:3])
    old_mask = sum(masks[f] for f in FAMILIES[3:])
    all_cross_snapshot = 0
    for path in buckets:
        positions = {}
        with path.open("rb") as stream:
            while chunk := stream.read(34 * 65536):
                if len(chunk) % 34:
                    raise ValueError("partial bucket row")
                for offset in range(0, len(chunk), 34):
                    i = chunk[offset + 33]
                    if i >= len(sources):
                        raise ValueError("unknown source index")
                    n_per_file[i] += 1
                    if labels[i] is not None:
                        key = chunk[offset:offset+33]
                        positions[key] = (positions.get(key, 0) + 1) | source_bit[i]
        for state in positions.values():
            multiplicity = state & COUNT_MASK
            hist[multiplicity] += 1
            crossed = bool(state & r2_mask and state & old_mask)
            all_cross_snapshot += crossed
            if multiplicity < cutoff:
                continue
            cohort = "above_cutoff" if multiplicity > cutoff else "at_cutoff"
            signature = tuple(f for f in FAMILIES if state & masks[f])
            cohorts[cohort][signature] += 1
            hist_files[cohort][(state >> COUNT_BITS).bit_count()] += 1
    if n_per_file != [s["accepted"] for s in sources]:
        raise ValueError("bucket source totals mismatch")
    above, at = cohorts.values()
    A, T = sum(above.values()), sum(at.values())
    if (A, T) != (sum(n for m,n in hist.items() if m > cutoff), hist[cutoff]):
        raise ValueError("cohort totals mismatch")
    if any(sum(hist_files[c].values()) != sum(cohorts[c].values()) for c in cohorts):
        raise ValueError("file membership totals mismatch")
    def bounds(a,t):
        return dict(above=a, at=t, top_bounds=top_bounds(a,t,T,at_selected))
    def property_bounds(predicate):
        return bounds(sum(n for k,n in above.items() if predicate(k)),
                      sum(n for k,n in at.items() if predicate(k)))
    multi_files = tuple(sum(n for f,n in h.items() if f > 1) for h in hist_files.values())
    return dict(
        histogram=dict(sorted(hist.items())),
        all_cross_snapshot_keys=all_cross_snapshot,
        threshold=cutoff, above_cutoff=A, at_cutoff=T, selected_at_cutoff=at_selected,
        top_keys=A+at_selected,
        source_families={f: dict(files=labels.count(f), observations=sum(
            s["accepted"] for s,label in zip(sources,labels) if label == f)) for f in FAMILIES},
        source_family_map=[dict(snapshot=s["snapshot"], path=s["path"], family=label,
                               observations=s["accepted"]) for s,label in zip(sources,labels)],
        different_files=bounds(*multi_files),
        different_families=property_bounds(lambda k: len(k) > 1),
        both_snapshots=property_bounds(lambda k: bool(set(k) & set(FAMILIES[:3]) and
                                                       set(k) & set(FAMILIES[3:]))),
        family_present={f: property_bounds(lambda k: f in k) for f in FAMILIES},
        family_exclusive={f: property_bounds(lambda k: k == (f,)) for f in FAMILIES},
        family_patterns={c: [{"families":list(k), "keys":v} for k,v in sorted(h.items())]
                         for c,h in cohorts.items()},
        file_count_histograms={c:dict(sorted(h.items())) for c,h in hist_files.items()},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot_root", type=Path)
    parser.add_argument("multiplicity_reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.multiplicity_reference.read_bytes()
    if hashlib.sha256(raw).hexdigest() != REFERENCE_SHA256:
        raise ValueError("unexpected full multiplicity reference")
    ref = json.loads(raw)
    top = ref["top_one_percent"]
    with tempfile.TemporaryDirectory() as work:
        buckets, sources = census.partition(args.snapshot_root, Path(work))
        labels = map_families(args.snapshot_root, sources)
        result = aggregate(buckets, sources, labels, top["cutoff_multiplicity"], top["keys_at_cutoff"])
    if (result["histogram"] != {int(k):v for k,v in ref["histogram"].items()}
            or result["top_keys"] != top["keys"]):
        raise ValueError("histogram does not match completed Q1 census")
    result.update(schema="mtdp.r2_repeat_provenance.v1", reference_sha256=REFERENCE_SHA256,
                  manifest_sha256=census.MANIFESTS, accepted=ref["accepted"], distinct_keys=ref["unique"])
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print({k:result[k] for k in ("top_keys", "different_files", "different_families", "both_snapshots")})


if __name__ == "__main__":
    main()
