# VERIFICATION — 这次实际跑过什么

本文件记录在打包完成时对仓库做的唯一一次全量接口检查。它证明的是「代码能加载、
能按官方接口走出合法着法」，不证明棋力。

## 环境

| 项目 | 值 |
|---|---|
| 日期 | 2026-12-13 03:11–03:16（GMT+8） |
| Python | 3.12.3 |
| numpy / numba | 2.2.6 / 0.68.1 |
| 平台 | macOS-15.1-arm64-arm-64bit |
| 裁判 | `official/Tablut.py`，未修改 |
| 命令 | `python harness/check_agents.py` |

## 结果

**22 / 22 个入口全部通过。**

每个入口做三件事：导入模块、构造 `Player`、各走一攻一守；
两个着法都交给官方 `Tablut.make_move()` 判合法。任何一步不合法即记 FAIL。

| 入口 | 结果 | 耗时 | 攻方首着 / 守方首着 |
|---|---|---:|---|
| `ours/Team36.py` | ok | 23.7s | `[[1, 4], [1, 6]] / [[2, 4], [2, 3]]` |
| `baselines/hk_hybrid_mcts/M04_v2.py` | ok | 19.1s | `[[0, 3], [2, 3]] / [[4, 6], [8, 6]]` |
| `baselines/hk_hybrid_mcts/M07_v2.py` | ok | 20.6s | `[[4, 1], [6, 1]] / [[4, 6], [5, 6]]` |
| `baselines/hk_hybrid_mcts/M08_v2.py` | ok | 20.9s | `[[8, 3], [7, 3]] / [[3, 4], [3, 5]]` |
| `baselines/hk_hybrid_mcts/M09_v2.py` | ok | 21.6s | `[[0, 3], [2, 3]] / [[3, 4], [3, 5]]` |
| `baselines/hk_hybrid_mcts/M10_v2.py` | ok | 6.8s | `[[3, 0], [3, 1]] / [[2, 4], [2, 3]]` |
| `baselines/zzx_alphabeta/TeamXX.py` | ok | 2.0s | `[[0, 3], [1, 3]] / [[4, 2], [5, 2]]` |
| `baselines/gcx_bitboard_pvs/Team03_v2.py` | ok | 6.1s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team04_v2.py` | ok | 5.9s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team05_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team06_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gcx_bitboard_pvs/Team10_v2.py` | ok | 6.3s | `[[0, 3], [1, 3]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_01.py` | ok | 9.6s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_02.py` | ok | 10.2s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_03.py` | ok | 10.2s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_04.py` | ok | 9.1s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_05.py` | ok | 9.2s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_06.py` | ok | 8.9s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_07.py` | ok | 9.4s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_08.py` | ok | 9.0s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_09.py` | ok | 9.0s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |
| `baselines/gll_numba_ab/Method_10.py` | ok | 10.8s | `[[0, 3], [0, 2]] / [[2, 4], [2, 3]]` |

耗时包含 numba 首次编译，所以同一进程里越靠后越快 —— 这不是性能指标。

## 这次检查暴露的两件事

1. **HK 与 zzx 两族不能缩时跑。** 它们的内部预算写死在类属性里（57.5 s / 58.8 s），
   把它们放进 8 s 或 20 s 的裁判时限，会直接超时判负。`--time-budget` 只适合冒烟，
   不适合测棋力。这一点已写进 `harness/run_match.py` 的注释与 `docs/REPRO.md`。
2. **同族内部版本只能靠文件指纹区分。** 五台 HK 版本首着就各不相同，但
   `results/arena20/REPORT.md` 里它们的指纹是同一个（按族算的），
   所以区分同族版本必须用 `docs/ARTIFACTS.md` 第 2 节的逐文件 SHA。

## 修订后复跑

删除 zzx 目录下两个未启用文件（`candidates/version2.py`、`candidates/README.md`，
后者引用的三个路径不在本仓库）并修正 `check_agents.py` 的导入方式之后，重新检查：

| 检查 | 结果 |
|---|---|
| 四个学习型预设 G / H / I / J 单独检查 | **4 / 4 通过** |
| 全量 22 个入口复跑 | **22 / 22 通过**（4 分 38 秒，exit 0） |

`check_agents.py` 的修正：包内模块（`candidates/G.py` 这种，内部写
`from candidates.learning import ...`）需要用父目录导入并带限定名；
此前只加文件所在目录，这类入口会报 `ModuleNotFoundError`。

## 没在这里验证的

- 完整对局的胜负（单局 1–4 分钟，见 `docs/REPRO.md` 第 2 节）。
- 三批联赛的重跑 —— 驱动脚本未随仓库提供，原因见 `docs/REPRO.md` 第 3 节。
- 报告正文的 100 局复赛 —— 数据源不在本仓库，见 `docs/ARTIFACTS.md` 第 3 节。
