from research.mtdp.decision_equivalence.lq_archive_control import audit_rows


def pos(signature,actions,owners):
    return dict(signatures={"Q":signature},actions=actions,owners=frozenset(owners),
                arenas=frozenset(owner.split(":")[0] for owner in owners))


def test_exclude_shared_owner_and_different_catalogue():
    rows = {
        "A":pos("1",["p"],["alpha:one"]),
        "B":pos("1",["p"],["alpha:one","beta:two"]),
        "C":pos("1",["z"],["beta:three"]),
        "D":pos("2",["p"],["omega:four"]),
    }
    out = audit_rows(rows,"Q")
    assert out["distinct_signatures"] == 2
    assert out["distinct_fen_pairs"] == 3
    assert out["disjoint_owners_pairs"] == 2
    assert out["different_legal_action_pairs"] == out["disjoint_owners_pairs_different_actions"] == 2
    assert out["covered_positions"] == out["covered_actions"] == 0


def test_count_positions_once_and_separate_cross_arena():
    rows = {
        "A":pos("1",["p","q"],["alpha:one"]),
        "B":pos("1",["p","q"],["beta:two"]),
        "C":pos("1",["p","q"],["alpha:three"]),
    }
    out = audit_rows(rows,"Q")
    assert out["valid_full_catalogue_pairs"] == 3
    assert out["cross_arena_full_catalogue_pairs"] == 2
    assert out["covered_positions"] == 3
    assert out["cross_arena_covered_actions"] == out["covered_actions"] == 6
