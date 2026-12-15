# VERIFICATION — what was actually run

Two checks were run on this repository in its current state: an interface sweep over
every entry point, and a rule-equivalence check of the submission against the referee.
Both show that the code loads, moves legally and follows the rules. Neither says
anything about playing strength.

## Environment

| Item | Value |
|---|---|
| Date | 2026-12-15, 22:46–22:48 (GMT+8) for the sweep; the equivalence check was re-run the same evening |
| Python | 3.12.3 |
| numpy / numba | 2.2.6 / 0.68.1 |
| Platform | macOS-15.1-arm64-arm-64bit |
| Referee | `official/Tablut.py`, unmodified |
| Commands | `python harness/check_agents.py`, then `python verify_team36.py` with the three files in one directory |

## 1. Interface sweep

**23 / 23 entry points passed** (3 min 18 s, exit code 0).

Each entry point does three things: import the module, construct `Player`, and ask for
one attacking and one defending move. Both moves go to the official
`Tablut.make_move()`, which decides legality. Any failure records FAIL.

| Entry point | Result | Time | Attacking / defending opening move |
|---|---|---:|---|
| `ours/Team36.py` | ok | 22.5s | `[[0, 3], [1, 3]] / [[2, 4], [2, 5]]` |
| `stage1/TeamXX_Champion.py` | ok | 22.2s | `[[3, 0], [3, 1]] / [[2, 4], [2, 3]]` |
| `baselines/hk_hybrid_mcts/M04_v2.py` | ok | 4.6s | `[[0, 3], [2, 3]] / [[4, 6], [8, 6]]` |
| `baselines/hk_hybrid_mcts/M07_v2.py` | ok | 4.6s | `[[4, 1], [6, 1]] / [[4, 6], [5, 6]]` |
| `baselines/hk_hybrid_mcts/M08_v2.py` | ok | 5.2s | `[[3, 8], [3, 7]] / [[3, 4], [3, 5]]` |
| `baselines/hk_hybrid_mcts/M09_v2.py` | ok | 5.5s | `[[0, 3], [2, 3]] / [[3, 4], [3, 5]]` |
| `baselines/hk_hybrid_mcts/M10_v2.py` | ok | 7.0s | `[[1, 4], [1, 6]] / [[2, 4], [2, 3]]` |
| `baselines/zzx_alphabeta/TeamXX.py` | ok | 2.0s | `[[0, 3], [1, 3]] / [[4, 2], [5, 2]]` |
| `baselines/gcx_bitboard_pvs/Team03_v2.py` | ok | 6.0s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team04_v2.py` | ok | 5.9s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team05_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team06_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team10_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_01.py` | ok | 9.0s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_02.py` | ok | 10.4s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_03.py` | ok | 9.6s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_04.py` | ok | 8.8s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_05.py` | ok | 8.6s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_06.py` | ok | 8.7s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_07.py` | ok | 9.3s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_08.py` | ok | 8.6s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_09.py` | ok | 8.8s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_10.py` | ok | 9.5s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |

Times include numba's first-use compilation, so later entries look faster within one
process. The two 22 s entries are the ones that compile the largest kernel set. These
numbers are not a performance measurement.

## 2. Rule-equivalence check

`verification/verify_team36.py` compares the submitted engine with the unmodified
referee. It reads `Team36.py` from its own directory, so the three files were copied
together first:

```bash
mkdir -p /tmp/verify36
cp official/Tablut.py ours/Team36.py verification/verify_team36.py /tmp/verify36/
cd /tmp/verify36 && python verify_team36.py
```

Output:

```
Verifying Team36.py (SHA-256: 6ee0251f92e4ea2a)...
PASS: All 8 special rule & dual-hash cases match Tablut.py 100%.
PASS: 40 random games (3361 plies, 16488 exhaustive legal-move checks, 1683 unblockable-ray proofs with 314 true hits & 0 false positives): 0 discrepancies.
```

The fingerprint line confirms that the file under test is the submitted one. The counts
are the ones quoted in §3.2 and Table A2 of the report. What the script covers is
described in [../verification/README.md](../verification/README.md).

## 3. Two things the sweep exposed

1. **Three of the five engines cannot be run on a short clock.** The submission, the
   Stage-1 champion and the HK family fix their internal budget as a class attribute
   (57.2 s, 57.5 s, 58.8 s) and expose no `time_budget` argument, so placing them under
   an 8 s or 20 s referee limit makes them lose on time immediately. The zzx and GLL
   families do accept `time_budget` and follow the shortened limit. `--time-budget` is
   good for a smoke test, not for measuring strength. This is noted in
   `harness/run_match.py` and `docs/REPRO.md`.
2. **Variants within a family can only be told apart by file fingerprint.** The five HK
   versions open with different moves, yet `results/arena20/REPORT.md` shows one
   fingerprint for all of them (it is computed per family). Distinguishing them requires
   the per-file SHA in `docs/ARTIFACTS.md` §2.

## 4. Earlier revisions

The first packaged sweep covered 22 entry points. Since then two unused files were
removed from the zzx directory (`candidates/version2.py`, and `candidates/README.md`,
which pointed at three paths that are not in this repository), the import logic in
`check_agents.py` was corrected, and the Stage-1 champion was added to `ENTRIES` when it
moved from `ours/` to `stage1/`.

| Check | Result |
|---|---|
| the four learned presets G / H / I / J, checked individually | **4 / 4 passed** |
| full sweep after the first revision | **22 / 22 passed** (4 min 38 s, exit 0) |
| full sweep in the current state | **23 / 23 passed** (3 min 18 s, exit 0) |

The fix in `check_agents.py`: a module inside a package (`candidates/G.py`, which itself
does `from candidates.learning import ...`) has to be imported from its parent directory
under its qualified name. Previously only the file's own directory was added, so such
entry points raised `ModuleNotFoundError`.

## 5. Not verified here

- Results of complete games (one game takes 1–4 minutes; see `docs/REPRO.md` §2).
- Re-running the three league batches — the driver is not part of this repository, see
  `docs/REPRO.md` §4.
- The report's 72-game benchmark and 80-game ablation — their raw records are not here,
  see `docs/ARTIFACTS.md` §3.
