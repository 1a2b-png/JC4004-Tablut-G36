# hk_hybrid_mcts — the MCTS–minimax hybrid family

Five presets of one engine, the family `ours/Team36.py` comes from: MCTS with PUCT for
tree search, a 14×10 (or 16×10) selective two-ply search at the leaf instead of a
rollout, and an α–β solver for forced lines inside that search.

Each file is **self-contained** (about 77.8 KB / 2103 lines), depends only on `numpy`
and `numba`, and exposes a single entry point, `class Player`.

## How the five differ

| File | Preset | `c_explore` | `prior_temp` | Leaf width | Batch |
|---|---|---:|---:|---|---:|
| `M04_v2.py` | PW with short-range heuristic playout | 1.6 | 30.0 | 10 × 8 | 96 |
| `M07_v2.py` | wide-root deep tactical hybrid | 1.45 | 32.0 | 16 × 10 | 40 |
| `M08_v2.py` | strong spatial prior with PW | 1.65 | 25.0 | 10 × 8 | 128 |
| `M09_v2.py` | tree reuse, static/dynamic mix | 1.55 | 28.0 | 10 × 8 | 128 |
| `M10_v2.py` | flagship anti-fork hybrid | 1.55 | 30.0 | 14 × 10 | 48 |

All five use `eval_tier=3` (`EVAL_STRATEGIC_V2`) and an internal budget of 58.8 s.

The difference is in parameters only, not in structure — which is why their SHA-256
values differ while their line counts are almost identical:

| File | Bytes | SHA-256 (first 16) |
|---|---:|---|
| `M04_v2.py` | 77,862 | `d708a5c2e9f5a4c7` |
| `M07_v2.py` | 77,810 | `cc83f505f86b9946` |
| `M08_v2.py` | 77,826 | `d35eb32502cdf9ef` |
| `M09_v2.py` | 77,763 | `89995f2b0a6e92ae` |
| `M10_v2.py` | 77,882 | `b58c7fe4addbb7a9` |

## Difference from the submission

`ours/Team36.py` is a variant of this family (M10's time management, without the disk
cache); see `ours/README.md`. Renaming `M10_v2.py` to stand in for the submission would
contradict both the parameter table and the SHA in the report.

## What is not archived

The source of M01, M02, M03, M05 and M06 was not kept; only the match record in
`match_log.txt` survives. The five curves for those variants in the
report's 90-game figure cannot be rerun from this repository.

## Running

```bash
python harness/run_match.py --attacker baselines/hk_hybrid_mcts/M10_v2.py \
                            --defender ours/Team36.py
```

The internal budget is fixed at 58.8 s and `time_budget` is not accepted; shortening
the referee's limit with `--time-budget` only makes this family lose on time.
