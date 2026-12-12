# champion-vs-top5 循环赛结果

- 生成时间：2026-12-11T17:07:55
- 裁判：`official/Tablut.py`（未修改），每局重新初始化官方初始棋盘
- 赛制：任意两机器人 2 局，攻守互换；共 30 局
- 裁判时间判定线：60 s / 方（累计，超时判负）
- 选手内部预算：58 s / 局（候选自留 2 s 余量）；每手思考上限 1.0 s
- 硬超时保护：65.0（仅用于捕获卡死，触发阈值不超过该方剩余时间 +1 s）
- 积分：胜 2 / 和 1 / 负 0；同分比较同分组内交手积分，仍相同则并列
- 环境：Python 3.12.3；macOS-15.1-arm64-arm-64bit

## 参赛版本（运行时文件 SHA-256 指纹）

| 机器人 | 名称 | 版本指纹 |
|---|---|---|
| Z2 | 选择性深搜 PVS（zzx） | `eeb60461535006ac` |
| Z3 | 战术增强 α–β（zzx） | `8b7e69dad353e7b0` |
| K1 | M07_v2 混合两层战术（HK） | `bef93cd3f4474ba8` |
| K2 | M10_v2 旗舰混合（HK） | `bef93cd3f4474ba8` |
| K3 | M04_v2 渐进拓宽 PW（HK） | `bef93cd3f4474ba8` |
| C1 | 冠军包 TeamXX_Champion（M10 变体，保守控时）（HK） | `bbae221faf5ed364` |

## 总积分榜

| 排名 | 机器人 | 总积分 | 总胜-和-负 | 攻方 胜/和/负 | 守方 胜/和/负 | 同分组内积分 | 未完成 | 场均攻方用时 | 场均守方用时 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | C1 | 15 | 7-1-2 | 2/1/2 | 5/0/0 | 0 | 0 | 23.61 s | 12.41 s |
| 2 | K2 | 14 | 7-0-3 | 3/0/2 | 4/0/1 | 0 | 0 | 23.58 s | 17.44 s |
| 3 | K1 | 11 | 5-1-4 | 2/0/3 | 3/1/1 | 0 | 0 | 18.71 s | 14.93 s |
| 4 | K3 | 9 | 4-1-5 | 1/1/3 | 3/0/2 | 0 | 0 | 15.49 s | 14.27 s |
| 5 | Z3 | 7 | 3-1-6 | 1/0/4 | 2/1/2 | 0 | 0 | 7.71 s | 18.98 s |
| 6 | Z2 | 4 | 2-0-8 | 1/0/4 | 1/0/4 | 0 | 0 | 5.85 s | 9.40 s |

## 逐局结果

| 局号 | 攻方 | 守方 | 胜方 | 攻方结果 | 结束原因 | 回合数 | 攻方用时 | 守方用时 | 种子 |
|---|---|---|---|---|---|---|---|---|---|
| champion-vs-top5-Z2Z3-1 | Z2 | Z3 | 攻方 | win | king_captured | 39 | 18.59 s | 18.02 s | 20261212 |
| champion-vs-top5-Z2Z3-2 | Z3 | Z2 | 攻方 | win | king_captured | 47 | 21.98 s | 22.94 s | 20261212 |
| champion-vs-top5-Z2K1-1 | Z2 | K1 | 守方 | loss | king_escaped | 30 | 14.96 s | 20.77 s | 20261213 |
| champion-vs-top5-Z2K1-2 | K1 | Z2 | 守方 | loss | king_escaped | 64 | 50.54 s | 30.18 s | 20261213 |
| champion-vs-top5-Z2K2-1 | Z2 | K2 | 守方 | loss | king_escaped | 18 | 8.98 s | 11.31 s | 20261214 |
| champion-vs-top5-Z2K2-2 | K2 | Z2 | 攻方 | win | king_captured | 37 | 40.23 s | 17.95 s | 20261214 |
| champion-vs-top5-Z2K3-1 | Z2 | K3 | 守方 | loss | king_escaped | 14 | 6.98 s | 9.22 s | 20261215 |
| champion-vs-top5-Z2K3-2 | K3 | Z2 | 攻方 | win | king_captured | 15 | 6.91 s | 6.98 s | 20261215 |
| champion-vs-top5-Z2C1-1 | Z2 | C1 | 守方 | loss | king_escaped | 18 | 8.98 s | 11.03 s | 20261216 |
| champion-vs-top5-Z2C1-2 | C1 | Z2 | 攻方 | win | king_captured | 33 | 27.87 s | 15.96 s | 20261216 |
| champion-vs-top5-Z3K1-1 | Z3 | K1 | 守方 | loss | king_escaped | 14 | 6.58 s | 8.81 s | 20261217 |
| champion-vs-top5-Z3K1-2 | K1 | Z3 | 攻方 | win | king_captured | 147 | 57.86 s | 51.32 s | 20261217 |
| champion-vs-top5-Z3K2-1 | Z3 | K2 | 守方 | loss | king_escaped | 44 | 21.39 s | 43.00 s | 20261218 |
| champion-vs-top5-Z3K2-2 | K2 | Z3 | 守方 | loss | king_escaped | 148 | 58.55 s | 51.21 s | 20261218 |
| champion-vs-top5-Z3K3-1 | Z3 | K3 | 守方 | loss | king_escaped | 16 | 7.46 s | 11.61 s | 20261219 |
| champion-vs-top5-Z3K3-2 | K3 | Z3 | 平局 | draw | repetition | 52 | 44.83 s | 26.01 s | 20261219 |
| champion-vs-top5-Z3C1-1 | Z3 | C1 | 守方 | loss | king_escaped | 40 | 19.66 s | 42.15 s | 20261220 |
| champion-vs-top5-Z3C1-2 | C1 | Z3 | 守方 | loss | king_escaped | 104 | 55.25 s | 43.25 s | 20261220 |
| champion-vs-top5-K1K2-1 | K1 | K2 | 守方 | loss | king_escaped | 30 | 29.91 s | 21.36 s | 20261221 |
| champion-vs-top5-K1K2-2 | K2 | K1 | 攻方 | win | king_captured | 45 | 37.22 s | 40.85 s | 20261221 |
| champion-vs-top5-K1K3-1 | K1 | K3 | 攻方 | win | king_captured | 29 | 22.34 s | 29.22 s | 20261222 |
| champion-vs-top5-K1K3-2 | K3 | K1 | 守方 | loss | king_escaped | 34 | 36.21 s | 29.93 s | 20261222 |
| champion-vs-top5-K1C1-1 | K1 | C1 | 守方 | loss | king_escaped | 26 | 26.41 s | 17.73 s | 20261223 |
| champion-vs-top5-K1C1-2 | C1 | K1 | 平局 | draw | repetition | 59 | 48.51 s | 48.95 s | 20261223 |
| champion-vs-top5-K2K3-1 | K2 | K3 | 攻方 | win | king_captured | 57 | 52.34 s | 51.20 s | 20261224 |
| champion-vs-top5-K2K3-2 | K3 | K2 | 守方 | loss | king_escaped | 54 | 44.99 s | 43.03 s | 20261224 |
| champion-vs-top5-K2C1-1 | K2 | C1 | 守方 | loss | king_escaped | 48 | 47.51 s | 40.78 s | 20261225 |
| champion-vs-top5-K2C1-2 | C1 | K2 | 攻方 | win | king_captured | 73 | 52.94 s | 55.72 s | 20261225 |
| champion-vs-top5-K3C1-1 | K3 | C1 | 守方 | loss | king_escaped | 22 | 22.00 s | 12.45 s | 20261226 |
| champion-vs-top5-K3C1-2 | C1 | K3 | 守方 | loss | king_escaped | 66 | 51.58 s | 41.50 s | 20261226 |

## 结束原因统计

| 结束原因 | 局数 | 说明 |
|---|---|---|
| `king_captured` | 10 | 王被吃，攻方胜 |
| `king_escaped` | 18 | 王到边格，守方胜 |
| `repetition` | 2 | 重复局面，平局 |

> 本表只包含实际跑完并落盘的局；未完成局不计积分，单独在“未完成”列标出。

---

> 运行方式：4 个进程分片并行，各片独立日志，合并后统一计分；裁定仍为同一份 `official/Tablut.py`。

## 四位组员的分组对照

| 组员 | 参赛 | 总积分 | 场均积分 | 最好名次 |
|---|---|---|---|---|
| zzx | 2 | 11 | 0.55 | 第 5 |
| HK | 4 | 49 | 1.23 | 第 1 |

## 组员之间的小组对抗（只统计跨组对局）

单元格为「本组得分／对局数（胜-和-负）」，行是自己，列是对方。

| 组员 | zzx | HK | 对外合计 |
|---|---|---|---|
| zzx | — | 7／16（3-1-12） | 7／16（3-1-12） |
| HK | 25／16（12-1-3） | — | 25／16（12-1-3） |

## 单台机器人指纹（入口文件 + 其本地依赖）

`上报版本`是赛中用于防换代码的目录级指纹，同一目录的多台机器人会相同；本列把范围收窄到入口文件及其真正 import 的本地模块，用来确认每一台的身份。

| 编号 | 组员 | 入口 | 本地文件数 | 单台指纹 |
|---|---|---|---|---|
| Z2 | zzx | `candidates.D` | 4 | `eeb60461535006ac` |
| Z3 | zzx | `candidates.B` | 4 | `8b7e69dad353e7b0` |
| K1 | HK | `M07_v2` | 1 | `a5948a2ff3435740` |
| K2 | HK | `M10_v2` | 1 | `815d5311660b2f06` |
| K3 | HK | `M04_v2` | 1 | `6ca7f98a6ac4f4b1` |
| C1 | HK | `TeamXX_Champion` | 1 | `bbae221faf5ed364` |

## 参赛来源

| 编号 | 组员 | 名称 | 模块 | 入选依据 |
|---|---|---|---|---|
| Z2 | zzx | 选择性深搜 PVS | `candidates.D` | round1 29 分，第 2 |
| Z3 | zzx | 战术增强 α–β | `candidates.B` | round1 26 分，第 3 |
| K1 | HK | M07_v2 混合两层战术 | `M07_v2` | 复赛并列第 1，14 分 |
| K2 | HK | M10_v2 旗舰混合 | `M10_v2` | 复赛并列第 1，14 分 |
| K3 | HK | M04_v2 渐进拓宽 PW | `M04_v2` | 复赛并列第 3，4 分 |
| C1 | HK | 冠军包 TeamXX_Champion（M10 变体，保守控时） | `TeamXX_Champion` | 另行提交，指定与前五对局 |

