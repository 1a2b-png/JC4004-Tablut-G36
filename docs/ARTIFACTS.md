# ARTIFACTS — which table comes from which file

Every number in the report either has the code that produced it listed here, or is
explicitly marked below as *not in this repository*. The marked entries are not
oversights, they are the boundary: better to state what is missing than to let a reader
assume it is all here.

## 1. Fingerprints of the submission and the two archived files

| File | Bytes | Lines | SHA-256 (first 16) |
|---|---:|---:|---|
| `ours/Team36.py` — the submission (M10X) | 64,890 | 1963 | `6ee0251f92e4ea2a` |
| `stage1/TeamXX_Champion.py` — superseded Stage-1 champion | 77,971 | 2103 | `4f5cbb8e7cf51d9f` |
| `verification/verify_team36.py` — rule-equivalence check | 6,813 | 155 | `744f14be01c313ba` |

`6ee0251f92e4ea2a` is the prefix the report's §3.1 and appendix cite. To check:

```bash
shasum -a 256 ours/Team36.py | cut -c1-16     # → 6ee0251f92e4ea2a
```

**It is a file-level fingerprint: renaming, reformatting or editing a single byte
invalidates it.** The copy here is byte-identical to the file that was submitted.

The other two are archive files. The champion is kept because
`results/champion-vs-top5` records its games as C1; the verification script is kept
because the report cites it by name.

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

## 3. Report sections ↔ files here

| Report location | Reproducible here | Corresponding file |
|---|---|---|
| §2.3 four mechanisms (transposition table, PVS/LMR, quiescence, single-line escape, asymmetric evaluation) | **yes** | `ours/Team36.py`; the mechanism table with line numbers is in `ours/README.md` |
| §2.4 time management (57.2 s cap, per-move budget, soft/hard deadlines, 4,096-node clock check) | **yes** | `ours/Team36.py` lines 1679, 1755, 1104 and 1235 |
| §3.1 zero-heap buffers, warm-up, no `cache=True` | **yes** | `ours/Team36.py`: `__init__` (1656), `_warmup_jit` (1728) |
| Figure 1 (kernel layout, class structure, per-move control flow) | **yes** | same file |
| §3.2 dual Zobrist hashing and rule equivalence | **yes** | `ours/Team36.py` (157, 337) and `verification/verify_team36.py` |
| §3.3 evaluation weights, move ordering, Algorithm 1 | **yes** | `ours/Team36.py`: weights 721–767, `score_ab_moves` (1020), `pick_next_move` (1071), `_select_move` (1787) |
| Table A1 (core hyperparameters of M10X) | **yes** | `ours/README.md`, with the line number of every parameter |
| Table A2, rule-equivalence row | **yes** | output of `verification/verify_team36.py`, see `verification/README.md` |
| Table A2, tournament rows (542 games across Stages 1 and 2) | no | raw logs are in the submission package, not here |
| §4.1 and Figure 2 (72-game nine-agent benchmark) | no | as above |
| §4.2, Table 2 and Figure 4 (80-game leave-one-out ablation) | no | as above |
| Figure 3 (Stage-1 preliminary experiments) | **partly** | only the v2 source of M04/M07/M08/M09/M10; M01–M03, M05 and M06 are not archived, see §5 |

The "no" entries all come from the report's own benchmark and ablation runs. Their
per-game records are stored with the submission package and **must not be pooled with
the supplementary leagues in §4** — different game counts, opponent pools and formats.

## 4. Supplementary leagues (unique to this repository)

Three batches, one protocol (official referee, 60 s per side for the whole game, two
games per pairing with colours swapped, 2 / 1 / 0 for win / draw / loss):

| Directory | Games | Coverage | Purpose |
|---|---:|---|---|
| `results/arena20/` | 380 | 20 agents (zzx 5, HK 5, GCX 5, GLL 5), two games per pairing | judge the real level of the four families; table in `REPORT.md` |
| `results/champion-vs-top5/` | 30 | the Stage-1 champion (C1) plus the top five, two games per pairing | where the champion sat among strong opponents |
| `results/combined21/` | 410 | 21 agents merged, ranked by points per game | everything in one table |

Each batch has `games.csv` (per-game summary), `games.jsonl` (per-game record with the
final board) and `standings.csv`. The "version fingerprints" table in
`arena20/REPORT.md` is **computed per family** (all five members show the same string)
and cannot distinguish variants within a family; use the per-file fingerprints in §2.

C1 is `stage1/TeamXX_Champion.py`. The submitted M10X did not play in any of these
three batches.

## 5. What is not archived

- **HK's M01–M06.** Only `baselines/hk_hybrid_mcts/match_log.txt` survives;
  the source was not saved. The ten-scheme, 90-game curve in the report's Figure 3(a)
  therefore **cannot be rerun here** — only the five archived versions can.
- **The 12 s screening tier of the Stage-1 comparison.** The `Player` classes here fix
  the internal budget (57.2 s for the submission, 57.5 s for the champion, 58.8 s for
  the five HK versions) and expose it as no parameter, so the short-clock tier of
  Figure 3(b) cannot be reproduced from the command line.
- **The report's own match records.** The 72-game benchmark, the 80-game ablation and
  the 542 games summarised in Table A2 are not in this repository; the code that
  produced them is the submission itself plus the baselines here.
- **The replayed loss records.** They are in the report's evidence bundle, not here
  (experiment records rather than code).

## 6. Recomputing the fingerprints

```bash
# one file
shasum -a 256 ours/Team36.py

# the submission and the two archived files
shasum -a 256 ours/Team36.py stage1/TeamXX_Champion.py verification/verify_team36.py

# every entry point in the repository
find ours stage1 baselines -name "*.py" -maxdepth 3 -exec shasum -a 256 {} + | sort -k2
```
