# official — referee and material provided by the course

Copied verbatim, not a byte changed. SHA-256 of the two code files:

| File | Bytes | SHA-256 (first 16) |
|---|---:|---|
| `Tablut.py` | 11,503 | `f4be9c6a3fff4364` |
| `Team00.py` | 1,904 | `cb8bad3fc79aaacd` |
| `requirements.txt` | 1,796 | the course's full environment snapshot |

## `Tablut.py`

The referee itself. The points that matter for reproduction:

- `TIME_BUDGET = 60.0` is the budget for **one side's whole game**, not per move.
- Timing out, an illegal move, or an exception loses the game outright (an attacker
  fault is scored `D`, a defender fault `A`).
- `play(attacker_player, defender_player)` — the attacker moves first and play runs
  until `check_if_game_over` decides.
- `make_move(is_attacker, move)` validates a move and returns `True`/`False`;
  `harness/check_agents.py` uses it to test whether an agent's move is legal.

Because `play()` reads a module-level constant, `--time-budget` in
`harness/run_match.py` works by setting `official.Tablut.TIME_BUDGET`. **That changes
only the losing threshold, not the engine's internal budget**, so it must not be used
as a short-clock comparison of strength (see `docs/REPRO.md` §2).

## `Team00.py`

The interactive example the course provides, 64 lines: `class Player` with
`play_attacker` / `play_defender` reading moves from stdin. Its use here is as a
reference for the interface shape:

```python
class Player:
    def play_attacker(self, board): ...
    def play_defender(self, board): ...
```

Every agent in this repository matches that shape. Note that it has **no** `__init__`
arguments, whereas most engines here accept `seed` or `time_budget`;
`harness/run_match.py` inspects the constructor signature before passing anything.

## `requirements.txt`

The course's full environment snapshot (UTF-16, including `torch`, `tensorflow` and
other packages unrelated to this assignment). Kept verbatim so the environment can be
checked against it. Only `numpy` and `numba` from the root `requirements.txt` are
actually used.
