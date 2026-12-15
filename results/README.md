# results — three supplementary batches

All three share one protocol: the official `official/Tablut.py`, 60 s per side for the
whole game, two games per pairing with colours swapped, 2 points for a win / 1 for a
draw / 0 for a loss, ties broken by head-to-head points.

| Directory | Games | Contents |
|---|---:|---|
| `arena20/` | 380 | 20-agent cross-family round robin (zzx 5 + HK 5 + GCX 5 + GLL 5) |
| `champion-vs-top5/` | 30 | the Stage-1 champion (C1) against the top five, six-agent round robin |
| `combined21/` | 410 | the two merged, 21 agents ranked by points per game (summary only, no per-game files) |

Files in each batch directory:

| File | Contents |
|---|---|
| `REPORT.md` | format, version fingerprints, final standings, cross-group table |
| `standings.csv` | standings, machine-readable |
| `games.csv` | one row per game: sides, result, move count, elapsed time, termination |
| `games.jsonl` | full per-game record including the final board, so any game can be replayed |
| `summary.json` | environment, parameters, aggregate statistics |

`combined21/` holds only `SUMMARY.md` and `standings_21.csv` — it is a merged view of
the two batches above.

## Reading these files

- **C1 is the Stage-1 champion, not the submission.** It is the agent now archived as
  [`../stage1/TeamXX_Champion.py`](../stage1/TeamXX_Champion.py), kept here so that
  these games stay traceable. The submitted M10X (`../ours/Team36.py`) did not play in
  any of these three batches.
- **The "version fingerprints" in `REPORT.md` are computed per family** (all five
  members of a family show the same string), so they cannot distinguish variants within
  a family. Per-file fingerprints are in `docs/ARTIFACTS.md` §2.
- **The cross-group table reads "points / games (W-D-L)".** An early version mistakenly
  counted draws as points; the figures now follow 2 / 1 / 0 and reconcile with
  `games.csv` line by line.
- **The two batches differ in length** (38 games per agent in the main table, 10 in the
  six-agent round robin), so `combined21` ranks by **points per game** and reports the
  score from each pool separately, so the reader can see how much of the average came
  from weaker opponents.
- **These are supplementary experiments outside the report.** The report's own runs —
  the 72-game nine-agent benchmark and the 80-game leave-one-out ablation, 542 official
  games in total across Stages 1 and 2 — are recorded in the submission package; the two
  sets differ in game count, opponent pool and format and must not be pooled. See
  `docs/ARTIFACTS.md` §3.
- The shard files `games.shard-*-of-4.jsonl` were an intermediate state of the same
  data (written for parallel runs) and are not committed; the merged `games.jsonl`
  holds the same 380 games.

## What is not here

The league driver that produced these three batches (sharding, resuming, cross-directory
`sys.path` isolation) depends on the layout of the original workspace and is not part of
this repository. What can be reproduced today is a single game, the interface check and
the rule-equivalence check — see `docs/REPRO.md` §4.
