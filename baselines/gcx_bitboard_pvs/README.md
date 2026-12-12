# gcx_bitboard_pvs — 位棋盘 PVS 家族

十条组合 × 两代（v1 / v2），共用一套位棋盘引擎。38 个文件里只有 5 个是真正的代码，
其余都是入口或调参变体。

## 必须先弄清的依赖方向

```
TeamNN_v1.py  ─┐
TeamNN_v2.py  ─┼→  finalists.py  ─┐
attack_*.py   ─┤                  ├→ player.py → search.py → evaluate.py → board.py
defend_*.py   ─┤                  │
gate_*.py     ─┘                  └→ （v1 直接走 player.Bot）
```

**五个共享模块的文件名不能改。** 入口脚本用的是裸名导入：

```python
from finalists import make_player      # Team06_v2.py
from player import Bot, COMBINATIONS    # Team06_v1.py
```

所以只能靠「一次只把这个目录放进 `sys.path`」来隔离，不能改名为 `gcx_finalists.py` 之类。

## 入口

| 文件 | 形态 | 说明 |
|---|---|---|
| `Team01_v1.py` … `Team10_v1.py` | `class Player(Bot)` | v1，用 `player.COMBINATIONS[<编号>]` |
| `Team03_v2.py`, `04`, `05`, `06`, `10` | 包装类，转调 `make_player(<编号>, "finals")` | v2 决赛版 |
| `attack_*.py`, `defend_*.py`, `gate_*.py`, `attacker_clock_e2.py` | 同上 | 单点调参实验，用于定位是哪个机制在起作用 |

v2 不是「同一个 Bot 换参数」：`finalists.py` 里有三个不同的骨架 ——

- `SplitBot`：攻守分别持一套配置（03、10 用）
- `ProofBot`：额外一个 3 s 的证明预算池，用于残局强制线（04 用）
- `Bot`：单配置（06 用）

## 跑

```bash
python harness/run_match.py --attacker baselines/gcx_bitboard_pvs/Team06_v2.py \
                            --defender ours/Team36.py
```

`check_agents.py` 默认检查 `Team03/04/05/06/10` 五个 v2 入口。

## 指纹

v2 入口都是 320 B，v1 都是 159 B —— 因为它们只做参数绑定，真正的代码在共享模块里。
所以**入口文件的 SHA 不足以标识一版行为**，要连同 `finalists.py` / `player.py` / `search.py` /
`evaluate.py` / `board.py` 一起看。逐文件指纹见 `docs/ARTIFACTS.md` 第 2.3 节。

## 一句话总结这一族的路子

位棋盘 + PVS（主变例搜索）+ 手工估值，估值里带围王压力和割点项。
v2 的改动不是单纯调参，而是换了骨架：攻守分离配置（`SplitBot`）、残局证明预算池（`ProofBot`），
以及部分组合的参数重排 —— 具体哪个机制在起作用，由 `attack_* / defend_* / gate_*` 这批单点实验定位。
