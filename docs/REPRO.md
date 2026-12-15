# REPRO — from nothing to a result

Work through this in order. Each step says roughly how long it takes and what it
produces.

## 0. Environment

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # numpy 2.2.6 + numba 0.68.1
python -c "import numpy, numba; print(numpy.__version__, numba.__version__)"
```

`requirements.txt` pins the two versions every check in
[VERIFICATION.md](VERIFICATION.md) was run on. numba and numpy have to match in major
version, otherwise the first compilation raises `AttributeError`. The course's
`official/requirements.txt` is a different, newer snapshot (`numpy==2.4.6`,
`numba==0.66.0`); that set was not tested here, and every statement below refers to the
pinned versions. The exact interpreter and library versions of the recorded sweep are
listed in [VERIFICATION.md](VERIFICATION.md).

## 1. Confirm the code runs (~3.5 minutes measured)

```bash
python harness/check_agents.py
```

Loads all 23 entry points, asks each for one attacking and one defending move, and lets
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

- **The 60 s is per side for the whole game**, not per move. The submission keeps a
  2.8 s margin internally (57.2 s); the HK family keeps 1.2 s (58.8 s), the Stage-1
  champion 2.5 s (57.5 s) and zzx 2.0 s (58.0 s).
- **Do not use `--time-budget` to measure strength.** It changes the referee's losing
  threshold, and only the zzx and GLL families accept a `time_budget` argument that
  follows it. The submission, the Stage-1 champion and the HK family fix their internal
  budgets in the class (57.2 s, 57.5 s, 58.8 s) and expose no such argument, so a 20 s
  limit makes them lose on time every game, which tells you nothing about their play.
  It is for smoke tests only.
- The numba cache is redirected to the system temporary directory (`NUMBA_CACHE_DIR`),
  so the repository stays clean. Deleting `/tmp/tablut_numba_cache` brings back the
  first-compilation cost.

## 3. Run the rule-equivalence check (~1 minute)

```bash
mkdir -p /tmp/verify36
cp official/Tablut.py ours/Team36.py verification/verify_team36.py /tmp/verify36/
cd /tmp/verify36 && python verify_team36.py
```

It compares the submitted engine with the unmodified referee on eight boundary and
capture positions and on 40 random games, and prints two `PASS` lines. The expected
output is in [../verification/README.md](../verification/README.md). The copy step is
needed because the script reads `Team36.py` from its own directory and imports the
referee from its own directory or its parent.

## 4. Reproducing the three leagues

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
| confirm the engine matches the referee's rules and hashes | yes | §3 |
| re-run a full 380-game or 30-game batch | no | needs the league driver; `results/` holds the original output |
| re-run the report's 72-game benchmark or 80-game ablation | no | see [ARTIFACTS.md](ARTIFACTS.md) §3 |

Every game in `results/*/games.jsonl` records both file names, fingerprints, the seed
and the final board, so "where did this number come from" can be traced game by game
without re-running anything.

## 5. Checking the fingerprint in the report

```bash
shasum -a 256 ours/Team36.py | cut -c1-16
# 6ee0251f92e4ea2a   ← matches the report's §3.1 and appendix
```

The per-file table is in [ARTIFACTS.md](ARTIFACTS.md) §1 and §2.

## 6. Checking the hyperparameters (Table A1)

All of them are in `ours/Team36.py`:

| Parameter | Line | Value |
|---|---:|---|
| `TT_BITS` (transposition table size) | 27 | 20 → 1,048,576 slots |
| `MAX_PLY` / `MAX_MOVES` | 33 / 34 | 64 / 256 |
| Aspiration window | 1866–1867 | ±180 cp, from depth 3 |
| Late move reduction | 1342–1354 | 1 ply (`i ≥ 6`), 2 plies (`i ≥ 18`, `depth ≥ 5`) |
| Quiescence depth `qleft` | 1262 | 4 |
| Attacker material and scarcity weights | 721–725 | 110 / 140, scarcity 45, 65, 60 |
| Defender material and scarcity weights | 727–730 | 95 / 185, scarcity 80, 70 |
| Throne-cross weights (attacker / defender) | 744–746, 754–755 | blocked +75; +560 / +320 |
| `time_budget_safe` (internal limit) | 1679 | 57.2 s |
| Wall-clock check interval | 1104, 1235 | every 4,096 nodes |
| Maximum depth per move | 1857 | 21 |

```bash
sed -n '27p;33,34p;1262p;1679p;1866,1867p' ours/Team36.py
```

## 7. One command for the three cheap checks

```bash
python harness/check_agents.py ours/Team36.py \
  && shasum -a 256 ours/Team36.py | cut -c1-16 \
  && sed -n '27p;1262p;1679p' ours/Team36.py
```

The three outputs answer: does it run, is it the right file, are the hyperparameters the
ones the report claims.
