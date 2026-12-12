# gcx_bitboard_pvs — the bitboard PVS family

Ten combinations × two generations (v1 / v2) sharing one bitboard engine. Of the 38
files, only five are engine code; the rest are entry points or single-change variants.

## The dependency direction, first

```
TeamNN_v1.py  ─┐
TeamNN_v2.py  ─┼→  finalists.py  ─┐
attack_*.py   ─┤                  ├→ player.py → search.py → evaluate.py → board.py
defend_*.py   ─┤                  │
gate_*.py     ─┘                  └→ (v1 goes straight to player.Bot)
```

**The five shared modules cannot be renamed.** The entry points import them by bare
name:

```python
from finalists import make_player      # Team06_v2.py
from player import Bot, COMBINATIONS    # Team06_v1.py
```

Isolation therefore works by putting only this directory on `sys.path` at a time; it
cannot be done by renaming to, say, `gcx_finalists.py`.

## Entry points

| File | Shape | Notes |
|---|---|---|
| `Team01_v1.py` … `Team10_v1.py` | `class Player(Bot)` | v1, uses `player.COMBINATIONS[<n>]` |
| `Team03_v2.py`, `04`, `05`, `06`, `10` | wrapper, delegates to `make_player(<n>, "finals")` | v2 finalists |
| `attack_*.py`, `defend_*.py`, `gate_*.py`, `attacker_clock_e2.py` | same shape | single-change experiments, used to attribute which mechanism matters |

v2 is not "the same Bot with other parameters": `finalists.py` holds three different
skeletons —

- `SplitBot`: separate configuration for attack and defence (used by 03, 10)
- `ProofBot`: an extra 3 s proof budget for endgame forced lines (used by 04)
- `Bot`: a single configuration (used by 06)

## Running

```bash
python harness/run_match.py --attacker baselines/gcx_bitboard_pvs/Team06_v2.py \
                            --defender ours/Team36.py
```

`check_agents.py` checks the five v2 entry points `Team03/04/05/06/10` by default.

## Fingerprints

Every v2 entry point is 320 B and every v1 is 159 B — they only bind parameters, the
real code is in the shared modules. So **an entry point's SHA does not identify a
behaviour**; `finalists.py`, `player.py`, `search.py`, `evaluate.py` and `board.py` have
to be checked with it. Per-file fingerprints are in `docs/ARTIFACTS.md` §2.3.

## The family in one sentence

Bitboard + PVS (principal variation search) + hand-written evaluation, with
king-surround pressure and cut-point terms. What v2 changed is not tuning but the
skeleton: split attack/defence configurations (`SplitBot`), an endgame proof budget
(`ProofBot`), and reordered parameters for some combinations. Which mechanism actually
matters was isolated with the `attack_* / defend_* / gate_*` experiments.
