"""Descriptive L/Q controls on the closed two-arena archive; no scores used."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path

from pedagogy.game import parse_fen
from research.mtdp.draught_master_adapter import create_engine
from research.mtdp.decision_equivalence import action_relative_archive as rel
from research.mtdp.decision_equivalence.fmjd_export import position_record


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def audit_rows(rows, name):
    matches = Counter()
    covered = set()
    cross_arena = set()
    for (a_fen,a),(b_fen,b) in combinations(sorted(rows.items()),2):
        if a["signatures"][name] != b["signatures"][name]:
            continue
        matches["distinct_fen_pairs"] += 1
        same_actions = a["actions"] == b["actions"]
        if not same_actions:
            matches["different_legal_action_pairs"] += 1
        if not a["owners"].isdisjoint(b["owners"]):
            continue
        matches["disjoint_owners_pairs"] += 1
        if not same_actions:
            matches["disjoint_owners_pairs_different_actions"] += 1
            continue
        matches["valid_full_catalogue_pairs"] += 1
        covered.update((a_fen,b_fen))
        if a["arenas"].isdisjoint(b["arenas"]):
            matches["cross_arena_full_catalogue_pairs"] += 1
            cross_arena.update((a_fen,b_fen))
    return dict(
        distinct_signatures=len({canonical(r["signatures"][name]) for r in rows.values()}),
        **{k:matches[k] for k in ("distinct_fen_pairs","different_legal_action_pairs",
                                  "disjoint_owners_pairs","disjoint_owners_pairs_different_actions",
                                  "valid_full_catalogue_pairs","cross_arena_full_catalogue_pairs")},
        covered_positions=len(covered),
        covered_actions=sum(len(rows[k]["actions"]) for k in covered),
        cross_arena_covered_positions=len(cross_arena),
        cross_arena_covered_actions=sum(len(rows[k]["actions"]) for k in cross_arena),
    )


def main():
    engine = create_engine()
    p = rel.ARCHIVE / "two-named-arenas-target16.json"
    catalogue_bytes = p.read_bytes()
    # Read only structural identities from the existing reference container;
    # strip score fields before all matching and computation.
    catalogue = {fen: {canonical(e["action"]) for e in entries}
                 for fen,entries in json.loads(catalogue_bytes)["action_scores_centimen"].items()}
    digest = hashlib.sha256()
    rows = {}
    owners = set()
    for p0 in sorted(rel.ARCHIVE.glob("two-named-arenas-decisions/*/10000/[0-9]*.json")):
        raw = p0.read_bytes()
        digest.update(str(p0.relative_to(rel.ARCHIVE)).encode()+b"\x00"+hashlib.sha256(raw).digest())
        archive = json.loads(raw)
        fen = archive["fen"]
        games = frozenset(archive["games"])
        if not games or fen in rows or any(":" not in g for g in games):
            raise ValueError(f"invalid or ambiguous ownership: {fen}")
        r = position_record(parse_fen(fen),"structural-only",engine)
        if r["fen"] != fen or {canonical(x) for x in r["actions"]} != catalogue[fen]:
            raise ValueError(f"pinned FMJD legal catalogue differs: {fen}")
        if len(r["actions"]) != archive["native_legal_actions"]:
            raise ValueError("archive count differs")
        if "K" in fen or any(len(route)!=2 or take or promote for route,take,promote in r["actions"]):
            raise ValueError("archived quiet candidate unexpectedly outside scope")
        owners.update(games)
        rows[fen] = dict(actions=r["actions"], signatures=r["signatures"], owners=games,
                         arenas=frozenset(g.rsplit(":",1)[0] for g in games))
    denominator = len(rows), sum(len(r["actions"]) for r in rows.values()),len(owners)
    if set(rows)!=set(catalogue) or denominator != (38,374,31):
        raise ValueError(f"unexpected archive denominators: {denominator}")
    controls = {method:audit_rows(rows,method) for method in ("E","L","LCB","Q")}
    baseline = rel.audit()
    if [baseline["methods"][k]["unique_cross_game_actions"] for k in
            ("absolute_move","radius_1","radius_2","radius_3")] != [354,301,101,23]:
        raise ValueError("baseline changed")
    result = dict(schema="mtdp.q2.closed_archive.lq.v1",positions=38,actions=374,owners=31,
                  archive_input_sha256=hashlib.sha256(catalogue_bytes).hexdigest(),
                  ordered_receipt_set_sha256=digest.hexdigest(),
                  fmjd_commit="0e5189fbb251bf5eaf2e613d0f878bb17c740311",
                  score_used=False,independent_admission=False,
                  controls=controls,action_relative_baseline=baseline["methods"])
    print(json.dumps(result, indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
