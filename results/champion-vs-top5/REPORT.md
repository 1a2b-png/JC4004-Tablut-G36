# champion-vs-top5 round-robin results

- Generated: 2026-12-11T17:07:55
- Referee: `official/Tablut.py` (unmodified), with the official opening position reset for every game
- Format: two games per pairing with colours swapped; 30 games in total
- Clock limit: 60 s per side for the whole game (a timeout loses)
- Internal budget: 58 s per game (the agent keeps a 2 s margin); at most 1.0 s per move
- Hard timeout guard: 65.0 s, used only to catch a hang; it fires at no more than the side's remaining time + 1 s
- Scoring: 2 for a win, 1 for a draw, 0 for a loss; ties broken by head-to-head points inside the tied group, otherwise shared
- Environment: Python 3.12.3; macOS-15.1-arm64-arm-64bit

## Entrants (runtime file SHA-256 fingerprints)

| Agent | Name | Fingerprint |
|---|---|---|
| Z2 | Selective PVS (zzx) | `eeb60461535006ac` |
| Z3 | Tactical α–β (zzx) | `8b7e69dad353e7b0` |
| K1 | M07_v2 two-ply tactical hybrid (HK) | `bef93cd3f4474ba8` |
| K2 | M10_v2 flagship hybrid (HK) | `bef93cd3f4474ba8` |
| K3 | M04_v2 progressive widening (HK) | `bef93cd3f4474ba8` |
| C1 | Champion package TeamXX_Champion (M10 variant, conservative clock) (HK) | `bbae221faf5ed364` |

## Final standings

| Rank | Agent | Points | W-D-L | As attacker W/D/L | As defender W/D/L | Head-to-head | Unfinished | Avg attacker time | Avg defender time |
|---|---|---|---|---|---|---|---|---|---|
| 1 | C1 | 15 | 7-1-2 | 2/1/2 | 5/0/0 | 0 | 0 | 23.61 s | 12.41 s |
| 2 | K2 | 14 | 7-0-3 | 3/0/2 | 4/0/1 | 0 | 0 | 23.58 s | 17.44 s |
| 3 | K1 | 11 | 5-1-4 | 2/0/3 | 3/1/1 | 0 | 0 | 18.71 s | 14.93 s |
| 4 | K3 | 9 | 4-1-5 | 1/1/3 | 3/0/2 | 0 | 0 | 15.49 s | 14.27 s |
| 5 | Z3 | 7 | 3-1-6 | 1/0/4 | 2/1/2 | 0 | 0 | 7.71 s | 18.98 s |
| 6 | Z2 | 4 | 2-0-8 | 1/0/4 | 1/0/4 | 0 | 0 | 5.85 s | 9.40 s |

## Game by game

| Game | Attacker | Defender | Winner | Attacker result | Termination | Plies | Attacker time | Defender time | Seed |
|---|---|---|---|---|---|---|---|---|---|
| champion-vs-top5-Z2Z3-1 | Z2 | Z3 | Attacker | win | king_captured | 39 | 18.59 s | 18.02 s | 20261212 |
| champion-vs-top5-Z2Z3-2 | Z3 | Z2 | Attacker | win | king_captured | 47 | 21.98 s | 22.94 s | 20261212 |
| champion-vs-top5-Z2K1-1 | Z2 | K1 | Defender | loss | king_escaped | 30 | 14.96 s | 20.77 s | 20261213 |
| champion-vs-top5-Z2K1-2 | K1 | Z2 | Defender | loss | king_escaped | 64 | 50.54 s | 30.18 s | 20261213 |
| champion-vs-top5-Z2K2-1 | Z2 | K2 | Defender | loss | king_escaped | 18 | 8.98 s | 11.31 s | 20261214 |
| champion-vs-top5-Z2K2-2 | K2 | Z2 | Attacker | win | king_captured | 37 | 40.23 s | 17.95 s | 20261214 |
| champion-vs-top5-Z2K3-1 | Z2 | K3 | Defender | loss | king_escaped | 14 | 6.98 s | 9.22 s | 20261215 |
| champion-vs-top5-Z2K3-2 | K3 | Z2 | Attacker | win | king_captured | 15 | 6.91 s | 6.98 s | 20261215 |
| champion-vs-top5-Z2C1-1 | Z2 | C1 | Defender | loss | king_escaped | 18 | 8.98 s | 11.03 s | 20261216 |
| champion-vs-top5-Z2C1-2 | C1 | Z2 | Attacker | win | king_captured | 33 | 27.87 s | 15.96 s | 20261216 |
| champion-vs-top5-Z3K1-1 | Z3 | K1 | Defender | loss | king_escaped | 14 | 6.58 s | 8.81 s | 20261217 |
| champion-vs-top5-Z3K1-2 | K1 | Z3 | Attacker | win | king_captured | 147 | 57.86 s | 51.32 s | 20261217 |
| champion-vs-top5-Z3K2-1 | Z3 | K2 | Defender | loss | king_escaped | 44 | 21.39 s | 43.00 s | 20261218 |
| champion-vs-top5-Z3K2-2 | K2 | Z3 | Defender | loss | king_escaped | 148 | 58.55 s | 51.21 s | 20261218 |
| champion-vs-top5-Z3K3-1 | Z3 | K3 | Defender | loss | king_escaped | 16 | 7.46 s | 11.61 s | 20261219 |
| champion-vs-top5-Z3K3-2 | K3 | Z3 | Draw | draw | repetition | 52 | 44.83 s | 26.01 s | 20261219 |
| champion-vs-top5-Z3C1-1 | Z3 | C1 | Defender | loss | king_escaped | 40 | 19.66 s | 42.15 s | 20261220 |
| champion-vs-top5-Z3C1-2 | C1 | Z3 | Defender | loss | king_escaped | 104 | 55.25 s | 43.25 s | 20261220 |
| champion-vs-top5-K1K2-1 | K1 | K2 | Defender | loss | king_escaped | 30 | 29.91 s | 21.36 s | 20261221 |
| champion-vs-top5-K1K2-2 | K2 | K1 | Attacker | win | king_captured | 45 | 37.22 s | 40.85 s | 20261221 |
| champion-vs-top5-K1K3-1 | K1 | K3 | Attacker | win | king_captured | 29 | 22.34 s | 29.22 s | 20261222 |
| champion-vs-top5-K1K3-2 | K3 | K1 | Defender | loss | king_escaped | 34 | 36.21 s | 29.93 s | 20261222 |
| champion-vs-top5-K1C1-1 | K1 | C1 | Defender | loss | king_escaped | 26 | 26.41 s | 17.73 s | 20261223 |
| champion-vs-top5-K1C1-2 | C1 | K1 | Draw | draw | repetition | 59 | 48.51 s | 48.95 s | 20261223 |
| champion-vs-top5-K2K3-1 | K2 | K3 | Attacker | win | king_captured | 57 | 52.34 s | 51.20 s | 20261224 |
| champion-vs-top5-K2K3-2 | K3 | K2 | Defender | loss | king_escaped | 54 | 44.99 s | 43.03 s | 20261224 |
| champion-vs-top5-K2C1-1 | K2 | C1 | Defender | loss | king_escaped | 48 | 47.51 s | 40.78 s | 20261225 |
| champion-vs-top5-K2C1-2 | C1 | K2 | Attacker | win | king_captured | 73 | 52.94 s | 55.72 s | 20261225 |
| champion-vs-top5-K3C1-1 | K3 | C1 | Defender | loss | king_escaped | 22 | 22.00 s | 12.45 s | 20261226 |
| champion-vs-top5-K3C1-2 | C1 | K3 | Defender | loss | king_escaped | 66 | 51.58 s | 41.50 s | 20261226 |

## Termination reasons

| Termination | Games | Meaning |
|---|---|---|
| `king_captured` | 10 | the king was captured, attacker wins |
| `king_escaped` | 18 | the king reached an edge, defender wins |
| `repetition` | 2 | repetition, draw |

> Only games that finished and were written to disk are counted. Unfinished games score nothing and are listed in the "unfinished" column.

---

> Run as four sharded processes with separate logs, merged and scored together; the same unmodified `official/Tablut.py` adjudicates throughout.

## Per-owner summary

| Owner | Agents | Points | Per game | Best rank |
|---|---|---|---|---|
| zzx | 2 | 11 | 0.55 | 5th |
| HK | 4 | 49 | 1.23 | 1st |

## Head-to-head between owners (cross-owner games only)

Cells read "points / games (W-D-L)"; each row is the owner, each column the opponent.

| Owner | zzx | HK | Total vs others |
|---|---|---|---|
| zzx | — | 7／16（3-1-12） | 7／16（3-1-12） |
| HK | 25／16（12-1-3） | — | 25／16（12-1-3） |

## Per-agent fingerprints (entry file plus its local imports)

The *reported* fingerprint is a directory-level hash used during the competition to prevent code swaps, so agents from one directory share it. The column below narrows the scope to the entry file and the local modules it actually imports, which identifies each agent individually.

| ID | Owner | Entry point | Local files | Per-agent fingerprint |
|---|---|---|---|---|
| Z2 | zzx | `candidates.D` | 4 | `eeb60461535006ac` |
| Z3 | zzx | `candidates.B` | 4 | `8b7e69dad353e7b0` |
| K1 | HK | `M07_v2` | 1 | `a5948a2ff3435740` |
| K2 | HK | `M10_v2` | 1 | `815d5311660b2f06` |
| K3 | HK | `M04_v2` | 1 | `6ca7f98a6ac4f4b1` |
| C1 | HK | `TeamXX_Champion` | 1 | `bbae221faf5ed364` |

## Entry provenance

| ID | Owner | Name | Module | Basis for entry |
|---|---|---|---|---|
| Z2 | zzx | Selective PVS | `candidates.D` | round 1, 29 pts, 2nd |
| Z3 | zzx | Tactical α–β | `candidates.B` | round 1, 26 pts, 3rd |
| K1 | HK | M07_v2 two-ply tactical hybrid | `M07_v2` | knockout, joint 1st, 14 pts |
| K2 | HK | M10_v2 flagship hybrid | `M10_v2` | knockout, joint 1st, 14 pts |
| K3 | HK | M04_v2 progressive widening | `M04_v2` | knockout, joint 3rd, 4 pts |
| C1 | HK | Champion package TeamXX_Champion (M10 variant, conservative clock) | `TeamXX_Champion` | submitted separately, run against the top five |

