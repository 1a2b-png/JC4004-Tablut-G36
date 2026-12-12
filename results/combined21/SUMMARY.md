# 21-agent summary (20 in the main table, plus champion C1)

- Main table, 380 games (`results/arena20/`): 19 opponents per agent, 38 games each
- Six-way round robin, 30 games (`results/champion-vs-top5/`): C1 against the top five, 5 opponents per agent, 10 games each
- Referee: `official/Tablut.py`; 2 for a win, 1 for a draw, 0 for a loss; two games per pairing with colours swapped
- **Ranking is by points per game** over every game actually played, because the two pools differ in length; each pool's score is shown alongside, so it is clear how much of the average came from weaker opponents

| Rank | ID | Owner | Name | Main games | Main pts | Six-way games | Six-way pts | Total games | Total pts | W | D | L | Per game | As attacker | As defender | Schedule |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | K2 | HK | M10_v2 flagship hybrid | 38 | 70 | 10 | 14 | 48 | 84 | 41 | 2 | 5 | 1.75 | 1.58 | 1.92 | 38 main games; 10 six-way games (top five only) |
| 2 | K1 | HK | M07_v2 two-ply tactical hybrid | 38 | 64 | 10 | 11 | 48 | 75 | 37 | 1 | 10 | 1.56 | 1.25 | 1.88 | 38 main games; 10 six-way games (top five only) |
| 3 | C1 | HK | Champion package TeamXX_Champion (M10 variant, conservative clock) |  |  | 10 | 15 | 10 | 15 | 7 | 1 | 2 | 1.50 | 1.00 | 2.00 | not in the 380-game main table; 10 six-way games (top five only) |
| 4 | K3 | HK | M04_v2 progressive widening | 38 | 48 | 10 | 9 | 48 | 57 | 26 | 5 | 17 | 1.19 | 0.88 | 1.50 | 38 main games; 10 six-way games (top five only) |
| 5 | K5 | HK | M09_v2 tree reuse and dynamic clock | 38 | 45 |  |  | 38 | 45 | 22 | 1 | 15 | 1.18 | 0.68 | 1.68 | 38 main games |
| 6 | Z1 | zzx | Balanced α–β | 38 | 45 |  |  | 38 | 45 | 20 | 5 | 13 | 1.18 | 0.63 | 1.74 | 38 main games |
| 7 | K4 | HK | M08_v2 spatial threat evaluation | 38 | 44 |  |  | 38 | 44 | 22 | 0 | 16 | 1.16 | 0.53 | 1.79 | 38 main games |
| 8 | Z3 | zzx | Tactical α–β | 38 | 48 | 10 | 7 | 48 | 55 | 24 | 7 | 17 | 1.15 | 0.92 | 1.38 | 38 main games; 10 six-way games (top five only) |
| 9 | T4 | shared | 04-v2 early proof | 38 | 42 |  |  | 38 | 42 | 20 | 2 | 16 | 1.11 | 0.74 | 1.47 | 38 main games |
| 10 | Z2 | zzx | Selective PVS | 38 | 49 | 10 | 4 | 48 | 53 | 24 | 5 | 19 | 1.10 | 0.83 | 1.38 | 38 main games; 10 six-way games (top five only) |
| 11 | T2 | shared | 03-v2 strong attack, patched defence | 38 | 41 |  |  | 38 | 41 | 16 | 9 | 13 | 1.08 | 0.68 | 1.47 | 38 main games |
| 12 | T1 | shared | 06-v2 tactical extension | 38 | 38 |  |  | 38 | 38 | 19 | 0 | 19 | 1.00 | 0.53 | 1.47 | 38 main games |
| 13 | T3 | shared | 10-v2 strong defence, patched attack | 38 | 38 |  |  | 38 | 38 | 18 | 2 | 18 | 1.00 | 0.63 | 1.37 | 38 main games |
| 14 | T5 | shared | 05-v2 defender-retaining PVS | 38 | 34 |  |  | 38 | 34 | 15 | 4 | 19 | 0.89 | 0.58 | 1.21 | 38 main games |
| 15 | P1 | code(1) | Method_04 phase layering | 38 | 28 |  |  | 38 | 28 | 12 | 4 | 22 | 0.74 | 0.47 | 1.00 | 38 main games |
| 16 | Z5 | zzx | Evolved evaluation | 38 | 27 |  |  | 38 | 27 | 13 | 1 | 24 | 0.71 | 0.16 | 1.26 | 38 main games |
| 17 | Z4 | zzx | Spatial control | 38 | 26 |  |  | 38 | 26 | 11 | 4 | 23 | 0.68 | 0.47 | 0.89 | 38 main games |
| 18 | P2 | code(1) | Method_01 strong baseline | 38 | 21 |  |  | 38 | 21 | 9 | 3 | 26 | 0.55 | 0.26 | 0.84 | 38 main games |
| 19 | P4 | code(1) | Method_06 null-move pruning + LMR | 38 | 19 |  |  | 38 | 19 | 8 | 3 | 27 | 0.50 | 0.21 | 0.79 | 38 main games |
| 20 | P5 | code(1) | Method_09 uncertainty-aware clock | 38 | 17 |  |  | 38 | 17 | 7 | 3 | 28 | 0.45 | 0.16 | 0.74 | 38 main games |
| 21 | P3 | code(1) | Method_02 threat space | 38 | 16 |  |  | 38 | 16 | 7 | 2 | 29 | 0.42 | 0.00 | 0.84 | 38 main games |

## Merged by owner

| Owner | Agents | Points | Games | Per game |
|---|---|---|---|---|
| HK | 6 | 320 | 230 | 1.39 |
| shared | 5 | 193 | 190 | 1.02 |
| zzx | 5 | 206 | 210 | 0.98 |
| code(1) | 5 | 101 | 190 | 0.53 |
