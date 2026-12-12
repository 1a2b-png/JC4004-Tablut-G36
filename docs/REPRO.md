# REPRO — from nothing to a result

Work through this in order. Each step says roughly how long it takes and what it
produces.

## 0. Environment

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # numpy + numba
python -c "import numpy, numba; print(numpy.__version__, numba.__version__)"
```

The experiments in this repository and the check in `docs/VERIFICATION.md` were run on
Python 3.12.3 / numpy 2.2.6 / numba 0.68.1 (macOS 15.1 arm64). numba and numpy have to
match in major version, otherwise the first compilation raises `AttributeError`. The
course's `official/requirements.txt` is a different, newer snapshot (`numpy==2.4.6`,
`numba==0.66.0`); that set was not tested here, and every statement below refers to the
versions measured above.

## 1. Confirm the code runs (~4 minutes measured)

```bash
python harness/check_agents.py
```

Loads all 22 entry points, asks each for one attacking and one defending move, and lets
the official referee judge legality. Continue only when every line reads `ok`. The first
run spends 15–30 s per agent compiling numba kernels; there is no shortcut.

One agent only:

```bash
python harness/check_agents.py ours/Team36.py
```

## 2. Play one complete game (1–4 minutes per game)

```bash
python harness/run_match.py \
    --attacker ours/Team36.py \
    --defender baselines/hk_hybrid_mcts/M10_v2.py \
    --record /tmp/game.json
```

It prints the winner (`A` attacker / `D` defender), the move count and the wall-clock
time; `--record` also writes the final board into the JSON.

Things to watch:

- **The 60 s is per side for the whole game**, not per move. The engines keep a 2.5 s
  margin internally (57.5 s for the submission).
- **Do not use `--time-budget` to measure strength.** It changes only the referee's
  losing threshold, not the engine's internal budget. Set it to 20 s and the HK and zzx
  families lose on time every game, which tells you nothing about their play. It is for
  smoke tests only.
- The numba cache is redirected to the system temporary directory (`NUMBA_CACHE_DIR`),
  so the repository stays clean. Deleting `/tmp/tablut_numba_cache` brings back the
  first-compilation cost.

## 3. Reproducing the three leagues

The three result batches are committed under `results/`. Re-running them needs the
league driver, which is considerably more involved than the single-game script
(sharding, resuming, cross-directory `sys.path` isolation, per-file fingerprints for each
agent) and is not part of this repository: it depends on the layout of the original
workspace, and importing it here would diverge from how `harness/run_match.py` loads
agents.

So the boundary of reproduction today is:

| Goal | Possible now | How |
|---|---|---|
| confirm the submission runs and moves legally | yes | §1, §2 |
| play one game between any two agents | yes | §2, change `--attacker/--defender` |
| replay a pairing's two games with colours swapped | yes | §2 twice, swapping arguments and `--seed` |
| re-run a full 380-game or 30-game batch | no | needs the league driver; `results/` holds the original output |
| re-run the report's 100-game knockout | no | see `docs/ARTIFACTS.md` §3 |

Every game in `results/*/games.jsonl` records both file names, fingerprints, the seed
and the final board, so "where did this number come from" can be traced game by game
without re-running anything.

## 4. Checking the fingerprint in the report

```bash
shasum -a 256 ours/Team36.py | cut -c1-16
# 4f5cbb8e7cf51d9f   ← matches the report's appendix
```

The per-file table is in `docs/ARTIFACTS.md` §2.

## 5. Checking the hyperparameters (Table A1)

All of them are in `ours/Team36.py`:

| Parameter | Line | Value |
|---|---:|---|
| `c_explore` (PUCT constant) | 2080 | 1.55 |
| `prior_temp` (prior temperature) | 2082 | 30.0 |
| `draw_contempt` | 2094 | 0.38 |
| `mm_w1 × mm_w2` (leaf width) | 2095–2096 | 14 × 10 |
| `eval_tier` (evaluation tier) | 2098 | 3 |
| `batch_iters` (batch ceiling) | 2102 | 48 |
| `time_budget_safe` (internal limit) | 1638 | 57.5 s |
| `max_nodes` | 1598 | 800,000 |

```bash
sed -n '2080,2102p' ours/Team36.py
```

## 6. One command for all three checks

```bash
python harness/check_agents.py ours/Team36.py \
  && shasum -a 256 ours/Team36.py | cut -c1-16 \
  && sed -n '1638p;2080p;2095p;2098p' ours/Team36.py
```

The three outputs answer: does it run, is it the right file, are the hyperparameters the
ones the report claims.
