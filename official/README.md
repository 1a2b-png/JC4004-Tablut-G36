# official — 作业提供的裁判与素材

原样拷贝，一个字节未改。两个文件的 SHA-256：

| 文件 | 字节 | SHA-256（前 16） |
|---|---:|---|
| `Tablut.py` | 11,503 | `f4be9c6a3fff4364` |
| `Team00.py` | 1,904 | `cb8bad3fc79aaacd` |
| `requirements.txt` | 1,796 | 课程给出的完整环境快照 |

## `Tablut.py`

裁判本体。几个和复现有关的点：

- `TIME_BUDGET = 60.0` 是**每方整局**的总预算，不是每手。
- 超时、非法着法、抛异常，都会直接判该方负（攻方出问题判 `D`，守方出问题判 `A`）。
- `play(attacker_player, defender_player)`：攻方先手，循环到 `check_if_game_over` 判定终局。
- `make_move(is_attacker, move)` 会校验合法性并返回 `True/False` —— `harness/check_agents.py`
  用它来验证一台智能体给出的着法是否合法。

因为 `play()` 里读的是模块级常量，`harness/run_match.py` 的 `--time-budget` 通过改
`official.Tablut.TIME_BUDGET` 生效。**这只改变判定线，不改变引擎内部预算**，
所以不要拿它做短时对棋力的对照（见 `docs/REPRO.md` 第 2 节）。

## `Team00.py`

官方给的手动对局示例，64 行，`class Player` 只提供 `play_attacker` / `play_defender`
的交互式输入。它的用处是对照接口形状：

```python
class Player:
    def play_attacker(self, board): ...
    def play_defender(self, board): ...
```

本仓库所有智能体都满足这个形状。注意它**没有** `__init__` 参数，而本仓库多数引擎接受
`seed` 或 `time_budget`；`harness/run_match.py` 会先看构造函数签名再决定传什么。

## `requirements.txt`

课程方给出的完整环境快照（UTF-16，含 `torch`、`tensorflow` 等与本作业无关的包）。
原样保留以便核对环境，实际只需根目录 `requirements.txt` 里的 `numpy` + `numba`。
