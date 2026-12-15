# ours — the submission

| Item | Value |
|---|---|
| File | `Team36.py` (the report calls the engine **M10X**) |
| Lines | 1963 |
| Bytes | 64,890 |
| SHA-256 | `6ee0251f92e4ea2a…` |
| Dependencies | `numpy`, `numba` (both in the official `requirements.txt`), no weight files |
| Interface | `class Player`, `play_attacker(board)` / `play_defender(board)` |

## What it is

A single-file Numba principal variation search engine for Tablut. The board is a flat
`int8[81]` array, moves are made and undone in place, and every search kernel runs
under `@njit`, so a node costs no heap allocation. `Player` exposes only the two
methods the referee calls; everything else is module-level kernels plus one driver
method, `_select_move`.

| Mechanism | What it does | Where |
|---|---|---|
| Transposition table | 1,048,576 slots, 64-bit full-key check, seven arrays pre-allocated once | `TT_BITS = 20` (27), allocated in `__init__` (1661–1667) |
| Iterative deepening + aspiration | depth 1…21, window ±180 cp from depth 3 | `_select_move` (1787), window at 1866–1867 |
| PVS + late move reductions | null-window probe on non-PV moves; quiet late moves reduced by 1 ply (`depth ≥ 3`, `i ≥ 6`) or 2 plies (`i ≥ 18`, `depth ≥ 5`) | `ab_search` (1225), reduction at 1342–1354 |
| Role-specific quiescence | up to 4 extra plies; a cutoff is forbidden when the attacker has an open king escape line or the defender faces a one-ply king capture, so blocks, captures and king escapes are all searched | `qsearch_apex` (1090), `qleft = 4` passed at 1262 |
| Exact single-line escape detection | with one open line the attacker can only block by sliding into that row or column, so each square is tested and blockability is decided exactly | `is_ray_blockable_by_attacker` (433), `find_king_open_rays` (365) |
| Root tactical screen | one-move wins, unblockable escapes, D4 symmetry deduplication of the opening moves, role-based pre-ordering | `root_tactical_filter` (1520), `_build_d4_tables` (79) |
| Asymmetric evaluation | attacker 140:110 with a scarcity penalty at `natt ≤ 9` and a blocked-throne bonus capped at +75; defender 185:95 with +560/+320 for three-sided throne-cross encirclement | `eval_apex_attacker` (820), weights at 721–767 |
| Dynamic draw rejection | repetition scores follow material; the defender accepts a draw only with at most two guards | `compute_draw_score` (1004) |
| Move ordering | table hint, one-move king escapes, captures pre-filtered by `is_capture_candidate`, two killers per ply, blocking moves, decaying history | `score_ab_moves` (1020), `pick_next_move` (1071) |
| Clock | game-wide budget capped at 57.2 s, per-move budget from the estimated remaining moves, soft and hard deadlines, wall clock checked every 4,096 nodes | `time_budget_safe` (1679), `_compute_budget` (1755), `is_time_up` (711) called at 1104 and 1235 |
| Dual Zobrist hashing | two hashes (h0, h1) maintained in O(1) per move, matching the referee's `ZOBRIST_SEED = 42` bit for bit | `compute_dual_hash` (157), `update_dual_hash_after_move` (337) |

Code structure: 26 module-level definitions, 23 of them `@njit` kernels, plus
`class Player` (1652) with `__init__` (1656), `_warmup_jit` (1728), `_compute_budget`
(1755), `_select_move` (1787) and the two entry points (1959, 1962). No kernel sets
`cache=True`: the submission writes no on-disk cache, so a read-only evaluation
directory cannot break it.

## How it differs from `stage1/TeamXX_Champion.py`

They are different engines, not two presets of one. The archived Stage-1 champion is a
PUCT MCTS hybrid with a 14×10 two-ply leaf search and an α–β solver inside it; M10X is
a compiled PVS engine with a transposition table and no tree statistics at all. The
champion is kept only because `results/champion-vs-top5` records its games — see
[`../stage1/README.md`](../stage1/README.md). **Do not submit the champion in place of
this file**: the parameter table and the SHA in the report would both fail.

## Hyperparameters (the source of Table A1 in the report)

| Parameter | Line | Value |
|---|---:|---|
| `TT_BITS` (table size) | 27 | 20 → 1,048,576 slots |
| `MAX_PLY` / `MAX_MOVES` | 33 / 34 | 64 / 256 |
| Aspiration window | 1866–1867 | ±180 cp, `depth ≥ 3` |
| Late move reduction | 1342–1354 | 1 ply (`i ≥ 6`), 2 plies (`i ≥ 18`, `depth ≥ 5`) |
| Quiescence depth | 1262 | `qleft = 4` |
| Attacker weights | 721–725, 744–746 | 110 / 140, scarcity 45, 65 and 60, blocked cross +75 |
| Defender weights | 727–730, 754–755 | 95 / 185, scarcity 80 and 70, cross +560 / +320 |
| `time_budget_safe` | 1679 | 57.2 s |
| Node clock interval | 1104, 1235 | every 4,096 nodes |
| Maximum depth per move | 1857 | 21 |

```bash
sed -n '27p;33,34p;1679p;1866,1867p' Team36.py
```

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

Constructing `Player()` calls `_warmup_jit()` (1728), which compiles the numba kernels
first — about 17 s on the machine the report used. That happens before the referee
starts its clock, so it does not count against the 60 s; the cost is that construction
itself takes that long. The class-level flag `_WARMED_UP` makes the second instance
cheap. The internal budget keeps 2.8 s of slack because a first move can still trigger
a new specialisation.
