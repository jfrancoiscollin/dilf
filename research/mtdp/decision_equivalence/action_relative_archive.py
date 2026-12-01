"""Structural reuse of quiet moves on the closed two-arena panel.

Reproduce with Python 3 from checkout, running this file. Archive at e100ba0.
Historical feasibility only. Every action is checked against all other positions,
so these are retrospective retrieval counts, not prospective hit rates. Matches
must be unique in both states and have disjoint archived game-owner sets.
No score enters a key, match, or metric. Absolute origin/destination is a simple
action-level control, distinct from the established L/Q state-level controls.
Radius uses the diagonal graph on the padded board, centered on both endpoints.
Paths may touch padded cells; offsets are geometric, not legal move distances.

Observed: 38/38 kingless quiet boards; 374 legal actions. For radii 1/2/3,
301/101/23 actions matched across games and 241/64/11 across arena files.
12/0/0 actions were ambiguous within their board. Absolute move control:
354 across games, 308 across arenas. Counts measure structural reuse only.
Next: compare archived L/Q controls on the identical population, then admission
and prospective score validation before any claim about ranking or search cost.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json

ARCHIVE = Path(__file__).resolve().parents[1] / "jass_benchmark/spatial-jass/replication"


def coords(square):
    row, offset = divmod(square - 1, 5)
    return row, 2 * offset + (1 - row % 2)


def describe(board, origin, dest, radius):
    row, col = coords(origin)
    dr, dc = coords(dest)
    offsets = [(i, j) for i in range(-radius, radius + 1)
               for j in range(-radius, radius + 1) if (i + j) % 2 == 0]
    def neighborhood(r, c):
        return tuple(board.get((r+i, c+j), ".") if 0 <= r+i < 10 and 0 <= c+j < 10
                     else "#" for i, j in offsets)
    return (dr-row, dc-col, neighborhood(row, col), neighborhood(dr, dc))


def audit():
    catalogue = json.loads((ARCHIVE / "two-named-arenas-target16.json").read_text())["action_scores_centimen"]
    panel = {}
    fallback = Counter()
    seen = set()
    for path in sorted(ARCHIVE.glob("two-named-arenas-decisions/*/10000/[0-9]*.json")):
        receipt = json.loads(path.read_text())
        fen = receipt["fen"]
        assert fen not in seen
        seen.add(fen)
        moves = [entry["action"] for entry in catalogue[fen]]
        assert len(moves) == receipt["native_legal_actions"]
        owners = frozenset(receipt["games"])
        assert owners
        turn, white, black = fen.split(":")
        if "K" in fen or any(len(route) != 2 or captures or flag for route, captures, flag in moves):
            fallback["king_capture_or_flag"] += 1
            continue
        def normalize(s):
            return s if turn == "W" else 51-s
        board = {}
        for side in (white, black):
            for token in side[1:].split(","):
                board[coords(normalize(int(token)))] = "M" if side[0] == turn else "O"
        keys = defaultdict(list)
        for (src, dst), _, _ in moves:
            a, b = normalize(src), normalize(dst)
            r, c = coords(a)
            u, v = coords(b)
            assert board[r,c] == "M" and (u,v) not in board and u-r == -1 and abs(v-c) == 1
            keys["absolute_move"].append((src,dst))
            for radius in (1, 2, 3):
                keys[f"radius_{radius}"].append(describe(board,a,b,radius))
        panel[fen] = owners, keys
    assert seen == set(catalogue) and len(seen) == 38
    result = {"positions": len(seen), "eligible": len(panel), "fallback": dict(fallback), "methods": {}}
    for method in next(iter(panel.values()))[1]:
        groups = defaultdict(list)
        for fen, (owners, keys) in panel.items():
            for key, count in Counter(keys[method]).items():
                groups[key].append((fen, owners, count))
        total = ambiguous = covered = cross_arena = 0
        covered_positions = set()
        for instances in groups.values():
            for fen, owners, count in instances:
                total += count
                if count > 1:
                    ambiguous += count
                elif any(n == 1 and owners.isdisjoint(other) for _, other, n in instances):
                    covered += 1
                    covered_positions.add(fen)
                    arenas = {owner.rsplit(":", 1)[0] for owner in owners}
                    if any(n == 1 and arenas.isdisjoint(o.rsplit(":", 1)[0] for o in other)
                           for _, other, n in instances):
                        cross_arena += 1
        result["methods"][method] = dict(actions=total, classes=len(groups),
            ambiguous_actions=ambiguous, unique_cross_game_actions=covered,
            unique_cross_arena_actions=cross_arena, positions_with_at_least_one_match=len(covered_positions))
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
