# stage1 — the superseded Stage-1 champion

| Item | Value |
|---|---|
| File | `TeamXX_Champion.py` |
| Lines | 2103 |
| Bytes | 77,971 |
| SHA-256 | `4f5cbb8e7cf51d9f49eb26c3693502656f4cf72a58e16d7d9977b68e5e48c691` |
| Dependencies | `numpy`, `numba` (both in the official `requirements.txt`) |
| Interface | `class Player(HybridMCTSPlayer)`, `play_attacker` / `play_defender` |

## What it is

The Stage-1 champion: a hybrid agent whose tree is searched with MCTS (PUCT
selection), but whose leaves are not evaluated by a rollout — they are searched
selectively for two plies, and inside that search sits an α–β solver for forced lines.
The root screens out moves after which the opponent can force a king capture.

| Layer | What it does | Key quantity |
|---|---|---|
| Root | forced-line screening, repetition avoidance | `use_root_guard`, `check_2ply_win`, `guard_2ply_fork` |
| Leaf | 14 × 10 selective two-ply search (width × depth) | `mm_w1=14`, `mm_w2=10` |
| Inside the leaf | α–β solver, expanded only when a tactical line exists | `use_solver=True` |
| Evaluation | strategic tier `EVAL_STRATEGIC_V2` | `eval_tier=3` |
| Clock | internal budget 57.5 s; batch size drops 48 → 16 → 8 under pressure | `time_budget_safe` (1638), `adaptive_time=True` |

Code structure: one implementation class `HybridMCTSPlayer` (from line 1563) plus 20
module-level `@njit` kernels. `Player` (line 2072) only binds preset values and holds
no logic. None of the kernels sets `cache=True`, so this agent also writes no on-disk
cache.

Preset values bound by `Player` (lines 2072–2103): `c_explore 1.55`,
`prior_temp 30.0`, `draw_contempt 0.38`, `mm_w1 × mm_w2 = 14 × 10`, `eval_tier 3`,
`batch_iters 48`, `max_nodes 800000`, `time_budget_safe 57.5 s`.

## Why it is kept

`results/champion-vs-top5/` records 30 games in which this agent played as **C1**
("Champion package TeamXX_Champion (M10 variant, conservative clock)"), and
`results/combined21/` ranks it. Deleting the file would leave those committed games
without the code that produced them, so it was moved here with `git mv` and its history
was preserved.

**It is not the submission.** The submitted agent is
[`../ours/Team36.py`](../ours/Team36.py), a Numba PVS engine with a different search,
different parameters and a different fingerprint. The file in this directory must stay
byte-identical: the league driver computes the C1 fingerprint from it.

## Running it

```bash
python harness/run_match.py \
    --attacker stage1/TeamXX_Champion.py \
    --defender ours/Team36.py
```

It is also part of the interface sweep: `python harness/check_agents.py` loads it and
asks for one legal move on each side.
