# JC4004-Tablut-G36

Coursework submission for JC4004 (Tablut agent competition), group 36: the submitted
agent, the four internal baseline families it was compared against, and the harness
used to run them.

Every number in the report either has the code that produced it and the raw output
here, or is explicitly marked as *not in this repository*. The mapping is in
[docs/ARTIFACTS.md](docs/ARTIFACTS.md) — including the gaps, which are stated rather
than implied.

---

## 1. The submission

| Item | Value |
|---|---|
| File | [`ours/Team36.py`](ours/Team36.py) — single file, 2103 lines |
| SHA-256 | `4f5cbb8e7cf51d9f49eb26c3693502656f4cf72a58e16d7d9977b68e5e48c691` |
| Dependencies | `numpy`, `numba` only (both in the official `requirements.txt`), no local modules |
| Interface | `class Player`, `play_attacker(board)` / `play_defender(board)` |

It runs as soon as it sits in the same directory as the referee — no extra files:

```bash
mkdir -p /tmp/submit && cp official/Tablut.py ours/Team36.py /tmp/submit/
cd /tmp/submit && python -c "
import Team36, Tablut
g = Tablut.Tablut(); g.play(Team36.Player(), Team36.Player())"
```

This is the agent the report calls *ours*, and the one labelled **C1** in the
cross-family league: forced-line screening at the root, a 14×10 selective two-ply
search at the leaves, an α–β solver inside that search, and batch downgrading
(48 → 16 → 8) under time pressure.

## 2. Layout

```
official/Tablut.py        the course referee, not a byte changed
ours/Team36.py            the submission
baselines/                four internal baseline families, each runnable on its own
  hk_hybrid_mcts/           MCTS–minimax hybrid (5 presets)
  zzx_alphabeta/            α–β family + 10 presets (includes trained weights)
  gcx_bitboard_pvs/         bitboard PVS + 38 variants
  gll_numba_ab/             numba-accelerated α–β (10 schemes)
harness/                  play a game, check every entry point
results/                  three match batches (CSV + per-game JSONL + reports)
docs/                     ARTIFACTS (table↔file map, fingerprints), REPRO, VERIFICATION
```

The four `baselines/` subdirectories were written by the four group members
independently. **File names and relative paths inside them are unchanged on purpose**:
two of the families import their helpers by bare name (`import board`,
`from evaluate import evaluate`), so renaming anything breaks them. Isolation is the
harness's job — it puts one family on `sys.path` at a time.

## 3. Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt      # numpy + numba
```

`official/requirements.txt` is the course's full environment snapshot (it also pins
packages unrelated to this assignment). It is kept verbatim for reference; only the
two packages above are needed.

## 4. Running

```bash
# one game: the submission attacks, the strongest HK baseline defends
# (each side gets 60 s for the whole game, as in the competition)
python harness/run_match.py \
    --attacker ours/Team36.py \
    --defender baselines/hk_hybrid_mcts/M10_v2.py

# the same pairing with colours swapped, writing the result as JSON
python harness/run_match.py \
    --attacker baselines/hk_hybrid_mcts/M10_v2.py \
    --defender ours/Team36.py --seed 7 --record /tmp/game.json

# load all 22 entry points and ask each for one legal attacking and defending move
# (measured at ~4 minutes; numba's first-use compilation dominates)
python harness/check_agents.py
```

One full sweep was run when the repository was packaged: **22 / 22 passed**, with
per-agent timings and opening moves recorded in
[docs/VERIFICATION.md](docs/VERIFICATION.md). It shows the code loads and moves
legally. It says nothing about playing strength.

`--time-budget` is for smoke tests only. It **cannot** speed up the HK and zzx
families: their internal budgets (57.5 s and 58.8 s) are fixed attributes of their
classes, so shortening the referee's limit only makes them lose on time. Use the
default 60 s for anything that measures strength.

## 5. Match results

All three batches share one protocol: official referee, 60 s per side for the whole
game, two games per pairing with colours swapped, 2 points for a win, 1 for a draw,
0 for a loss. Each directory documents its own method and keeps the per-game record.

| Batch | Games | Contents | File |
|---|---:|---|---|
| `results/arena20` | 380 | 20-agent cross-family round robin (our 5 + HK 5 + teammate 5 + teammate 5), each agent meeting 19 opponents twice | [REPORT.md](results/arena20/REPORT.md) |
| `results/champion-vs-top5` | 30 | the submission against the top five, six-agent round robin | [REPORT.md](results/champion-vs-top5/REPORT.md) |
| `results/combined21` | 410 | the two batches merged, 21 agents ranked by points per game | [SUMMARY.md](results/combined21/SUMMARY.md) |

Ranked by points per game (the two batches differ in length, so an average is the
only fair comparison):

| Rank | Agent | Owner | Games | Points | Per game |
|---:|---|---|---:|---:|---:|
| 1 | M10_v2 flagship hybrid | HK | 48 | 84 | 1.75 |
| 2 | M07_v2 wide-root tactical hybrid | HK | 48 | 75 | 1.56 |
| 3 | **Team36 (this submission)** | HK / ours | 10 | 15 | 1.50 |
| 4 | M04_v2 progressive widening | HK | 48 | 57 | 1.19 |

Averaged by owner: HK 1.39, teammate 1.02, zzx 0.98, teammate 0.53. Our own α–β family
(zzx) is not weak when defending; the gap is concentrated in attacking, which is what
pushed the final choice towards the hybrid design.

> These three batches are **supplementary experiments run outside the report**, to
> check the four families against each other before submitting. The report's 100-game
> knockout and its 12-set controlled experiments are recorded separately by the member
> who wrote the report. The two sets use different game counts, opponent pools and
> formats and must not be pooled.

## 6. Known gaps

- **Early variants are not archived.** Only the match record survives for HK's
  M01–M06; their source was not kept (M04's v2 is here). The M01–M06 curve in the
  report cannot be rerun from this repository.
- **Two families' internal budgets are not adjustable.** See the last paragraph of §4.
- **`results/` holds supplementary experiments.** The report's 100-game knockout is not
  here; see the note at the end of §5.
- Only the merged `games.jsonl` is kept. The shard files (`games.shard-*.jsonl`) were
  an intermediate state of the same data and are not committed.

## 7. Licence and disclosure

Coursework submission. Copyright belongs to the four members of group 36; provided for
marking and verification only, with no permission to redistribute or reuse. See
[LICENSE](LICENSE).

The use of generative AI is disclosed in §5 and the acknowledgements of the report.
