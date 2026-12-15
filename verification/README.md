# verification — rule equivalence of the submission

| Item | Value |
|---|---|
| File | `verify_team36.py` |
| Bytes | 6,813 |
| SHA-256 | `744f14be01c313ba2b32608da6f484a7cad1a1a791422f789c7847e3e83eb3ae` |
| Dependencies | `numpy`, `numba`, plus the unmodified referee and the submission |

## What it checks

The script freezes the submitted `Team36.py` and compares it with the unmodified
official `Tablut.py`, which is the only authority on the rules.

1. **Eight hand-built boundary and capture positions.** King leaving the castle,
   defender captured against the castle, attacker captured against the castle, the
   three-attacker capture of a defender while the king sits in the castle, the
   four-surround of a king in the castle, the three-surround of a king next to the
   castle, the open two-surround, and a multi-capture. For each one it asserts that
   the referee accepts the move, that the engine's board after the move equals the
   referee's board, that both Zobrist hashes (attacker-bound and defender-bound) match
   before and after, and that undo restores the original position.
2. **Forty random games, up to 120 plies each, seed 12345.** On every ply it compares
   both hashes with the referee. Every fifteenth ply it replays *every* move the engine
   generated on the referee and requires each one to be accepted, which is an
   exhaustive legal-move comparison rather than a sample. It also brute-forces the
   single-line escape detector: whenever `is_unblockable_defender_threat` fires, it
   tries every attacker reply and asserts that none of them stops the defender's
   immediate win, so a false positive would fail the run.

## How to run it

The script reads `Team36.py` from its own directory for the fingerprint line and
imports `Tablut` and `Team36` from its own directory or its parent. The repository
keeps the three files in three directories, so copy them together first:

```bash
mkdir -p /tmp/verify36
cp official/Tablut.py ours/Team36.py verification/verify_team36.py /tmp/verify36/
cd /tmp/verify36 && python verify_team36.py
```

## Output

```
Verifying Team36.py (SHA-256: 6ee0251f92e4ea2a)...
PASS: All 8 special rule & dual-hash cases match Tablut.py 100%.
PASS: 40 random games (3361 plies, 16488 exhaustive legal-move checks, 1683 unblockable-ray proofs with 314 true hits & 0 false positives): 0 discrepancies.
```

These are the figures quoted in §3.2 and Table A2 of the report. The fingerprint line
is the check that the file under test is the submitted one.

## Scope

The script proves rule and hashing equivalence. It says nothing about playing
strength, and it does not need to be submitted with the agent — it is archived here
because the report cites it by name.
