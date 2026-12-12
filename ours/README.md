# ours — the submission

| Item | Value |
|---|---|
| File | `Team36.py` |
| Lines | 2103 |
| Bytes | 77,971 |
| SHA-256 | `4f5cbb8e7cf51d9f…` |
| Dependencies | `numpy`, `numba` (both in the official `requirements.txt`) |
| Interface | `class Player(HybridMCTSPlayer)`, `play_attacker` / `play_defender` |

## What it is

A hybrid agent: the tree is searched with MCTS (PUCT selection), but a leaf is not
evaluated by a rollout — it is searched selectively for two plies, and inside that
search sits an α–β solver for forced lines. The three layers divide as follows.

| Layer | What it does | Key quantity |
|---|---|---|
| Root | forced-line screening; discards moves after which the opponent can force a king capture | skips moves losing within two plies |
| Leaf | 14 × 10 selective two-ply search (width × depth) | `mm_w1=14`, `mm_w2=10` |
| Inside the leaf | α–β solver, expanded only when a tactical line exists | forced capture / forced escape |
| Evaluation | strategic tier `EVAL_STRATEGIC_V2` (`eval_tier=3`) | corridor term: −1.05 single line, −0.35 more at V2, total −1.40 |
| Clock | internal budget 57.5 s; batch size drops from 48 to 16, then to 8 | `<8 s` or `<0.35 s/move` → 16; `<3 s` or `<0.15 s/move` → 8 |

Code structure: one implementation class `HybridMCTSPlayer` (from line 1563, 13 methods)
plus 20 module-level `@njit` kernels. `Player` (line 2072) only binds preset values and
holds no logic.

## How it relates to `baselines/hk_hybrid_mcts/M10_v2.py`

Same engine. 58 lines differ, of two kinds:

1. **20 `@njit(cache=True)` decorators become `@njit` (40 of the 58 lines).** The
   submission writes no on-disk cache — if the evaluation directory is read-only,
   writing it fails. Report §3.1 must say *cache is not enabled*; saying "sets
   `cache=True`" is the opposite of what the code does.
2. **Time management (18 lines).** Internal budget 58.8 → 57.5 s; margins 0.12 → 0.20
   and 0.08 → 0.15; the fixed batch of 48 becomes a staged 48 → 16 → 8.

So **do not rename `M10_v2.py` and pass it off as the submission**: both the parameter
table and the SHA in the report would fail.

## Hyperparameters (the source of Table A1 in the report)

```bash
sed -n '2080,2102p' Team36.py
```

| Parameter | Value |
|---|---|
| `c_explore` | 1.55 |
| `prior_temp` | 30.0 |
| `draw_contempt` | 0.38 |
| `mm_w1 × mm_w2` | 14 × 10 |
| `eval_tier` | 3 (`EVAL_STRATEGIC_V2`) |
| `batch_iters` | 48 |
| `time_budget_safe` | 57.5 s |
| `max_nodes` | 800,000 |

## Running it alone

```bash
# in the same directory as the referee
mkdir -p /tmp/submit && cp ../official/Tablut.py Team36.py /tmp/submit/
cd /tmp/submit && python -c "
import Team36, Tablut
Tablut.Tablut().play(Team36.Player(), Team36.Player())"
```

Or from the repository root, through the shared entry point:

```bash
python harness/run_match.py --attacker ours/Team36.py --defender baselines/hk_hybrid_mcts/M10_v2.py
```

Constructing `Player()` calls `_warmup_jit()` (line 1709), which compiles the numba
kernels first. That happens before the referee starts its clock, so it does not count
against the 60 s; the cost is that construction itself takes ten-odd seconds. If the
warm-up is incomplete the first move can still trigger a new specialisation — one
reason the internal budget keeps a 2.5 s margin.
