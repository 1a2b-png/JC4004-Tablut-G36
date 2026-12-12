# Tablut agents (Method_01 ~ Method_10)

Ten Tablut agents, numbered to match the ten schemes described in the group's internal
write-up. Each file is a **standalone, self-contained** agent: rules, evaluation and
search all live inside it, and it depends only on `numpy` and `numba` (both in
`requirements.txt`).

## File ↔ scheme

| File | Scheme |
|---|---|
| `Method_01.py` | strong baseline: iterative-deepening α–β with hand-written evaluation |
| `Method_02.py` | threat-space search: reinforced king-surround threats |
| `Method_03.py` | cut-point evaluation: scores the chokepoints on the king's escape routes |
| `Method_04.py` | phase layering: opening / middlegame / endgame weight switches |
| `Method_05.py` | opponent modelling: records the opponent's move preferences and counters them |
| `Method_06.py` | null-move pruning + LMR |
| `Method_07.py` | multi-PV root search |
| `Method_08.py` | exact endgame search: deepens when few pieces remain |
| `Method_09.py` | uncertainty-aware time management |
| `Method_10.py` | combined: merges the main mechanisms above |

## Environment

- Python 3.12 (the instructor's test environment); dependencies in `requirements.txt`,
  which must include `numpy` and `numba`.
- Every agent compiles its kernels in the `Player` constructor, so **compilation does
  not eat into the 60 s game budget**, as the official framework requires.

## Testing a single agent with the official framework

In `Tablut.py`, point the import at the scheme to test (without `.py`):

```python
module = __import__("Method_03")
```

then run:

```bash
python Tablut.py
```

The framework calls `play_attacker()` / `play_defender()` and applies its own win,
legality and timing checks.

## Compliance notes

- Rules (movement, captures, the three king-capture cases, win conditions, repetition)
  mirror the official `Tablut.py` item by item; board state was verified identical over
  40 random games.
- Every agent interacts with the framework only through `play_attacker()` and
  `play_defender()`, returning `[[from_row, from_col], [to_row, to_col]]` with 0-based
  indices.
- Every agent manages its own clock and always returns a legal move within the 60 s
  budget.

---

## Running it inside this repository

The section above is the family's own documentation, kept as written. Here there is no
need to edit `Tablut.py`: point the shared entry point at the file instead.

```bash
python harness/run_match.py --attacker baselines/gll_numba_ab/Method_04.py \
                            --defender ours/Team36.py
```

The ten files are individually self-contained (about 14.7 KB each), depend only on
`numpy` + `numba`, and expose a single entry point, `class Player`. On load, this
directory goes to the front of `sys.path`, so the identically named `Method_*.py` files
do not collide.

`check_agents.py` checks all ten by default.

### Where this family differs from the rest of the repository

- Its `Player` does not accept `time_budget`; the internal budget is fixed in the file.
  Shortening the referee's limit with `--time-budget` only makes it lose on time, so it
  cannot be used for a short-clock comparison.
- `nb_results_preliminary_20261210_203248.{json,md}` in this directory is the family's
  own 90-game preliminary record. It is a different batch from the three under
  `results/` and must not be pooled with them.
