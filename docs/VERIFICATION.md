# VERIFICATION — what was actually run

This file records the one full interface check performed on this repository when it was
packaged. It shows the code loads and produces legal moves through the official
interface. It says nothing about playing strength.

## Environment

| Item | Value |
|---|---|
| Date | 2026-12-13 03:11–03:16 (GMT+8) |
| Python | 3.12.3 |
| numpy / numba | 2.2.6 / 0.68.1 |
| Platform | macOS-15.1-arm64-arm-64bit |
| Referee | `official/Tablut.py`, unmodified |
| Command | `python harness/check_agents.py` |

## Result

**22 / 22 entry points passed.**

Each entry point does three things: import the module, construct `Player`, and ask for
one attacking and one defending move. Both moves go to the official
`Tablut.make_move()`, which decides legality. Any failure records FAIL.

| Entry point | Result | Time | Attacking / defending opening move |
|---|---|---:|---|
| `ours/Team36.py` | ok | 23.7s | `[[1, 4], [1, 6]] / [[2, 4], [2, 3]]` |
| `baselines/hk_hybrid_mcts/M04_v2.py` | ok | 19.1s | `[[0, 3], [2, 3]] / [[4, 6], [8, 6]]` |
| `baselines/hk_hybrid_mcts/M07_v2.py` | ok | 20.6s | `[[4, 1], [6, 1]] / [[4, 6], [5, 6]]` |
| `baselines/hk_hybrid_mcts/M08_v2.py` | ok | 20.9s | `[[8, 3], [7, 3]] / [[3, 4], [3, 5]]` |
| `baselines/hk_hybrid_mcts/M09_v2.py` | ok | 21.6s | `[[0, 3], [2, 3]] / [[3, 4], [3, 5]]` |
| `baselines/hk_hybrid_mcts/M10_v2.py` | ok | 6.8s | `[[3, 0], [3, 1]] / [[2, 4], [2, 3]]` |
| `baselines/zzx_alphabeta/TeamXX.py` | ok | 2.0s | `[[0, 3], [1, 3]] / [[4, 2], [5, 2]]` |
| `baselines/gcx_bitboard_pvs/Team03_v2.py` | ok | 6.1s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team04_v2.py` | ok | 5.9s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team05_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team06_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team10_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_01.py` | ok | 9.6s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_02.py` | ok | 10.2s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_03.py` | ok | 10.2s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_04.py` | ok | 9.1s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_05.py` | ok | 9.2s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_06.py` | ok | 8.9s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_07.py` | ok | 9.4s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_08.py` | ok | 9.0s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_09.py` | ok | 9.0s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_10.py` | ok | 10.8s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |

Times include numba's first-use compilation, so later entries look faster within one
process. These numbers are not a performance measurement.

## Two things this check exposed

1. **The HK and zzx families cannot be run on a short clock.** Their internal budgets are
   fixed class attributes (57.5 s / 58.8 s); placing them under an 8 s or 20 s referee
   limit makes them lose on time immediately. `--time-budget` is good for a smoke test,
   not for measuring strength. This is noted in `harness/run_match.py` and
   `docs/REPRO.md`.
2. **Variants within a family can only be told apart by file fingerprint.** The five HK
   versions open with different moves, yet `results/arena20/REPORT.md` shows one
   fingerprint for all of them (it is computed per family). Distinguishing them requires
   the per-file SHA in `docs/ARTIFACTS.md` §2.

## Re-run after the revision

Two unused files were removed from the zzx directory (`candidates/version2.py`, and
`candidates/README.md`, which pointed at three paths that are not in this repository)
and the import logic in `check_agents.py` was corrected. The check was then repeated:

| Check | Result |
|---|---|
| the four learned presets G / H / I / J, checked individually | **4 / 4 passed** |
| full sweep of 22 entry points | **22 / 22 passed** (4 min 38 s, exit 0) |

The fix in `check_agents.py`: a module inside a package (`candidates/G.py`, which itself
does `from candidates.learning import ...`) has to be imported from its parent directory
under its qualified name. Previously only the file's own directory was added, so such
entry points raised `ModuleNotFoundError`.

## Not verified here

- Results of complete games (one game takes 1–4 minutes; see `docs/REPRO.md` §2).
- Re-running the three league batches — the driver is not part of this repository, see
  `docs/REPRO.md` §3.
- The report's 100-game knockout — its data source is not here, see
  `docs/ARTIFACTS.md` §3.
