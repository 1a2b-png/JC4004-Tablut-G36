# ARTIFACTS — which table comes from which file

Every number in the report either has the code that produced it listed here, or is
explicitly marked below as *not in this repository*. The marked entries are not
oversights, they are the boundary: better to state what is missing than to let a reader
assume it is all here.

## 1. Fingerprint of the submission

| Item | Value |
|---|---|
| File | `ours/Team36.py` |
| Bytes | 77,971 |
| SHA-256 (first 16) | `4f5cbb8e7cf51d9f` |
| SHA-256 (full) | `4f5cbb8e7cf51d9f49eb26c3693502656f4cf72a58e16d7d9977b68e5e48c691` |
| Lines | 2103 |

This is the prefix the report's appendix cites. To check:

```bash
shasum -a 256 ours/Team36.py | cut -c1-16     # → 4f5cbb8e7cf51d9f
```

**It is a file-level fingerprint: renaming or reformatting invalidates it.** The copy
here is byte-identical to the file that was submitted; only the name changed, from
`TeamXX_Champion.py` to the `Team36.py` the assignment requires.

## 2. Fingerprints of the four baseline families

All are the first 16 hex digits of SHA-256 and can be checked line by line.

### 2.1 `baselines/hk_hybrid_mcts` — MCTS–minimax hybrid

| File | Bytes | SHA-256 |
|---|---:|---|
| `M04_v2.py` | 77,862 | `d708a5c2e9f5a4c7` |
| `M07_v2.py` | 77,810 | `cc83f505f86b9946` |
| `M08_v2.py` | 77,826 | `d35eb32502cdf9ef` |
| `M09_v2.py` | 77,763 | `89995f2b0a6e92ae` |
| `M10_v2.py` | 77,882 | `b58c7fe4addbb7a9` |

### 2.2 `baselines/zzx_alphabeta` — α–β family

The engine `TeamXX.py` (16,789 B, `4cc7c0011f32939e`) plus one `Player` subclass is one
candidate. The ten small files under `candidates/` only set parameters; the search lives
in the engine. `candidates/models/` holds the weights the four learned presets G/H/I/J
need — without them those four do not start.

| File | Bytes | SHA-256 |
|---|---:|---|
| `TeamXX.py` | 16,789 | `4cc7c0011f32939e` |
| `candidates/A.py` | 101 | `fe85c367190f2c2d` |
| `candidates/B.py` | 128 | `4670f03ea3d1d5e6` |
| `candidates/C.py` | 121 | `75899095a3422bc7` |
| `candidates/D.py` | 128 | `73987eec3b11ab78` |
| `candidates/E.py` | 112 | `af4e27bd87214c27` |
| `candidates/F.py` | 117 | `ad7676c1140d1432` |
| `candidates/G.py` | 118 | `60e9ec5fef6a2b35` |
| `candidates/H.py` | 102 | `ca58d4718021062a` |
| `candidates/I.py` | 93 | `c8cd2a4dc9bb861f` |
| `candidates/J.py` | 106 | `8cc09722d277c90f` |

### 2.3 `baselines/gcx_bitboard_pvs` — bitboard PVS

The entry points are `TeamNN_v*.py` (about 160–320 B, binding parameters only); the
search lives in five shared modules: `search.py`, `evaluate.py`, `board.py`, `player.py`
and `finalists.py`. **Those five names cannot change**: the entry scripts import them by
bare name (`from finalists import ...`).

| File | Bytes | SHA-256 |
|---|---:|---|
| `Team03_v2.py` | 320 | `7466514f62aa7de5` |
| `Team04_v2.py` | 320 | `1077a95c4aa166f2` |
| `Team05_v2.py` | 320 | `cd1600b57d3ec202` |
| `Team06_v2.py` | 320 | `2b25256beede9598` |
| `Team10_v2.py` | 320 | `741d7c3fa8442a23` |
| *v1 and the remaining variants* | | see `git log --stat` in the directory |

### 2.4 `baselines/gll_numba_ab` — numba-accelerated α–β

| File | Bytes | SHA-256 |
|---|---:|---|
| `Method_01.py` | 14,766 | `cfa25e7d4d13f96a` |
| `Method_02.py` | 14,750 | `f5deb86a75082f24` |
| `Method_03.py` | 14,751 | `35bac1c0a0b28846` |
| `Method_04.py` | 14,751 | `15467f1d9089604f` |
| `Method_05.py` | 14,750 | `f66e4d24a090bb75` |
| `Method_06.py` | 14,750 | `7e638287d0d0ef9b` |
| `Method_07.py` | 14,751 | `9a6ccecf805baa04` |
| `Method_08.py` | 14,749 | `ef4c688edafffe9a` |
| `Method_09.py` | 14,750 | `13f78bfb3ea20c48` |
| `Method_10.py` | 14,754 | `fbfc67a79b35b552` |

`README.md` and `nb_results_preliminary_*.{json,md}` in the same directory are the
family's own 90-game preliminary record, kept as written.

## 3. Report tables ↔ files here

| Report location | Reproducible here | Corresponding file |
|---|---|---|
| §2.4 clock comparison (12 s screening / 60 s formal) | no | held by the member who wrote the report; the 12 s figure comes from *lowering the internal budget* to 12 s, a different protocol from the 60 s here |
| §4 knockout, 100 games (5-group round robin) | no | as above; there is also a separate 270-game preliminary record |
| Fig. 1 (score rate and attack/defence split) | no | same source as §2.4 |
| Fig. 2 (five-group head-to-head matrix) | no | same source as §4 |
| Fig. 3(a) (M01–M10, 90 games) | **partly** | only the v2 source of M04/M07/M08/M09/M10; M01–M03, M05 and M06 are not archived, see §5 |
| Fig. 3(b) (attack/defence split before and after) | no | same as §2.4 |
| Fig. 4 (IPS / structure scatter) | no | from the 80-game LOO experiment, not in this repository |
| Table A1 (final agent hyperparameters) | **yes** | `ours/Team36.py`: `c_explore 1.55`, `prior_temp 30.0`, `draw_contempt 0.38`, `14×10`, `eval_tier 3`, `batch 48`, `57.5 s`, `max_nodes 800000` |
| Table A2 (12 sets × 50 games) | no | held by the member who wrote the report |

The six "no" entries all come from the report's own knockout and controlled experiments.
Their summary tables and per-game records are stored elsewhere in the submission and
**must not be pooled with the supplementary leagues in §4** — different game counts,
opponent pools and formats.

## 4. Supplementary leagues (unique to this repository)

Three batches, one protocol (official referee, 60 s per side for the whole game, two
games per pairing with colours swapped, 2 / 1 / 0 for win / draw / loss):

| Directory | Games | Coverage | Purpose |
|---|---:|---|---|
| `results/arena20/` | 380 | 20 agents, two games per pairing | judge the real level of the four families; table in `REPORT.md` |
| `results/champion-vs-top5/` | 30 | submission + top five, two games per pairing | where the submission sits among strong opponents |
| `results/combined21/` | 410 | 21 agents merged, ranked by points per game | everything in one table |

Each batch has `games.csv` (per-game summary), `games.jsonl` (per-game record with the
final board) and `standings.csv`. The "version fingerprints" table in
`arena20/REPORT.md` is **computed per family** (all five members show the same string)
and cannot distinguish variants within a family; use the per-file fingerprints in §2.

## 5. What is not archived

- **HK's M01–M06.** Only `baselines/hk_hybrid_mcts/match_log.txt` survives;
  the source was not saved. The ten-scheme, 90-game curve in the report's Fig. 3(a)
  therefore **cannot be rerun here** — only the five archived versions can.
- **The 12 s internal-budget tier.** The `Player` classes here fix the internal budget at
  57.5 s (submission) and 58.8 s (the five HK versions) and expose it as no parameter,
  so the short-clock screening tier of §2.4 cannot be reproduced from the command line.
- **The two original records of the encircled defender losses.** They are in the
  report's evidence bundle, not here (experiment records rather than code).

## 6. Recomputing the fingerprints

```bash
# one file
shasum -a 256 ours/Team36.py

# every entry point in the repository
find ours baselines -name "*.py" -maxdepth 3 -exec shasum -a 256 {} + | sort -k2
```
