"""Reconstruct the closed cohort for exclusions only; never score it.
Run from repository root with PYTHONPATH=. and pinned game_engine.py.
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "q2_selfplay"
EXPECTED = "ded9cea95ff75958dbe6482a5905d0b5232c7abae37662dd4b394f79a5fe2124"
GENERATOR = "ee547d7660bce309e2c36e4b418059ff3b6b52a7d80a877b212fbf6933d352e0"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def recover(rules, output):
    source = ROOT / "generate.py"
    if sha(source.read_bytes()) != GENERATOR:
        raise ValueError("historical generator checksum mismatch")
    spec = importlib.util.spec_from_file_location("closed_q2_generator", source)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    engine = mod.load(rules)
    games = mod.make(engine)
    payload = "".join(mod.canon(game) + "\n" for game in games).encode("utf-8")
    if len(games) != 256 or sum(len(g["moves"]) for g in games) != 30292:
        raise ValueError("historical cohort counts mismatch")
    if sha(payload) != EXPECTED:
        raise ValueError("historical cohort checksum mismatch")
    with output.open("xb") as f:
        f.write(payload)
    print(json.dumps({"games": len(games), "plies": 30292,
                      "sha256": EXPECTED, "purpose": "exclusions only"}))

if __name__ == "__main__":
    recover(Path(sys.argv[1]), Path(sys.argv[2]))
