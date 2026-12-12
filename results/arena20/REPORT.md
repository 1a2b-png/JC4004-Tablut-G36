# arena20 循环赛结果

- 生成时间：2026-12-11T16:52:25
- 裁判：`official/Tablut.py`（未修改），每局重新初始化官方初始棋盘
- 赛制：任意两机器人 2 局，攻守互换；共 380 局
- 裁判时间判定线：60 s / 方（累计，超时判负）
- 选手内部预算：58 s / 局（候选自留 2 s 余量）；每手思考上限 1.0 s
- 硬超时保护：65.0（仅用于捕获卡死，触发阈值不超过该方剩余时间 +1 s）
- 积分：胜 2 / 和 1 / 负 0；同分比较同分组内交手积分，仍相同则并列
- 环境：Python 3.12.3；macOS-15.1-arm64-arm-64bit

## 参赛版本（运行时文件 SHA-256 指纹）

| 机器人 | 名称 | 版本指纹 |
|---|---|---|
| Z1 | 均衡 α–β（zzx） | `e6c8a150bf3f37b5` |
| Z2 | 选择性深搜 PVS（zzx） | `eeb60461535006ac` |
| Z3 | 战术增强 α–β（zzx） | `8b7e69dad353e7b0` |
| Z4 | 空间控制（zzx） | `337b3fd819ca3b67` |
| Z5 | 进化评分（zzx） | `ce9f43228530ae70` |
| K1 | M07_v2 混合两层战术（HK） | `bef93cd3f4474ba8` |
| K2 | M10_v2 旗舰混合（HK） | `bef93cd3f4474ba8` |
| K3 | M04_v2 渐进拓宽 PW（HK） | `bef93cd3f4474ba8` |
| K4 | M08_v2 空间威胁估值（HK） | `bef93cd3f4474ba8` |
| K5 | M09_v2 树复用与动态控时（HK） | `bef93cd3f4474ba8` |
| T1 | 06-v2 战术延伸（组内分享） | `7b83b2c641d47535` |
| T2 | 03-v2 强攻补守（组内分享） | `7b83b2c641d47535` |
| T3 | 10-v2 强守补攻（组内分享） | `7b83b2c641d47535` |
| T4 | 04-v2 提前查杀（组内分享） | `7b83b2c641d47535` |
| T5 | 05-v2 守方保留 PVS（组内分享） | `7b83b2c641d47535` |
| P1 | Method_04 相位分层（tablut代码(1)） | `fcf748a9968701fb` |
| P2 | Method_01 强基线（tablut代码(1)） | `fcf748a9968701fb` |
| P3 | Method_02 威胁空间（tablut代码(1)） | `fcf748a9968701fb` |
| P4 | Method_06 空着裁剪 + LMR（tablut代码(1)） | `fcf748a9968701fb` |
| P5 | Method_09 不确定性控时（tablut代码(1)） | `fcf748a9968701fb` |

## 总积分榜

| 排名 | 机器人 | 总积分 | 总胜-和-负 | 攻方 胜/和/负 | 守方 胜/和/负 | 同分组内积分 | 未完成 | 场均攻方用时 | 场均守方用时 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | K2 | 70 | 34-2-2 | 15/2/2 | 19/0/0 | 0 | 0 | 19.47 s | 7.92 s |
| 2 | K1 | 64 | 32-0-6 | 13/0/6 | 19/0/0 | 0 | 0 | 22.01 s | 8.90 s |
| 3 | Z2 | 49 | 22-5-11 | 8/2/9 | 14/3/2 | 0 | 0 | 8.64 s | 8.18 s |
| 4 | K3 | 48 | 22-4-12 | 7/4/8 | 15/0/4 | 3 | 0 | 18.64 s | 12.73 s |
| 5 | Z3 | 48 | 21-6-11 | 10/0/9 | 11/6/2 | 1 | 0 | 9.65 s | 12.79 s |
| 6 | K5 | 45 | 22-1-15 | 6/1/12 | 16/0/3 | 2 | 0 | 20.57 s | 8.85 s |
| 6 | Z1 | 45 | 20-5-13 | 5/2/12 | 15/3/1 | 2 | 0 | 7.66 s | 8.64 s |
| 8 | K4 | 44 | 22-0-16 | 5/0/14 | 17/0/2 | 0 | 0 | 21.85 s | 13.62 s |
| 9 | T4 | 42 | 20-2-16 | 7/0/12 | 13/2/4 | 0 | 0 | 17.76 s | 21.96 s |
| 10 | T2 | 41 | 16-9-13 | 2/9/8 | 14/0/5 | 0 | 0 | 14.03 s | 17.02 s |
| 11 | T1 | 38 | 19-0-19 | 5/0/14 | 14/0/5 | 2 | 0 | 18.52 s | 17.43 s |
| 11 | T3 | 38 | 18-2-18 | 6/0/13 | 12/2/5 | 2 | 0 | 18.73 s | 21.14 s |
| 13 | T5 | 34 | 15-4-19 | 4/3/12 | 11/1/7 | 0 | 0 | 17.20 s | 22.56 s |
| 14 | P1 | 28 | 12-4-22 | 4/1/14 | 8/3/8 | 0 | 0 | 8.03 s | 8.62 s |
| 15 | Z5 | 27 | 13-1-24 | 1/1/17 | 12/0/7 | 0 | 0 | 8.70 s | 6.43 s |
| 16 | Z4 | 26 | 11-4-23 | 3/3/13 | 8/1/10 | 0 | 0 | 9.83 s | 5.42 s |
| 17 | P2 | 21 | 9-3-26 | 2/1/16 | 7/2/10 | 0 | 0 | 7.30 s | 9.40 s |
| 18 | P4 | 19 | 8-3-27 | 2/0/17 | 6/3/10 | 0 | 0 | 7.19 s | 9.72 s |
| 19 | P5 | 17 | 7-3-28 | 1/1/17 | 6/2/11 | 0 | 0 | 7.04 s | 10.79 s |
| 20 | P3 | 16 | 7-2-29 | 0/0/19 | 7/2/10 | 0 | 0 | 7.43 s | 9.01 s |

## 逐局结果

| 局号 | 攻方 | 守方 | 胜方 | 攻方结果 | 结束原因 | 回合数 | 攻方用时 | 守方用时 | 种子 |
|---|---|---|---|---|---|---|---|---|---|
| arena20-Z1Z2-1 | Z1 | Z2 | 平局 | draw | repetition | 226 | 56.25 s | 56.26 s | 20261212 |
| arena20-Z1Z2-2 | Z2 | Z1 | 守方 | loss | king_escaped | 38 | 18.95 s | 16.38 s | 20261212 |
| arena20-Z1Z3-1 | Z1 | Z3 | 平局 | draw | repetition | 70 | 34.26 s | 34.26 s | 20261213 |
| arena20-Z1Z3-2 | Z3 | Z1 | 守方 | loss | king_escaped | 40 | 19.69 s | 17.95 s | 20261213 |
| arena20-Z1Z4-1 | Z1 | Z4 | 攻方 | win | king_captured | 27 | 12.79 s | 12.97 s | 20261214 |
| arena20-Z1Z4-2 | Z4 | Z1 | 守方 | loss | king_escaped | 26 | 12.97 s | 10.63 s | 20261214 |
| arena20-Z1Z5-1 | Z1 | Z5 | 守方 | loss | king_escaped | 8 | 3.99 s | 2.24 s | 20261215 |
| arena20-Z1Z5-2 | Z5 | Z1 | 平局 | draw | repetition | 15 | 7.98 s | 6.98 s | 20261215 |
| arena20-Z1K1-1 | Z1 | K1 | 守方 | loss | king_escaped | 18 | 9.03 s | 15.03 s | 20261216 |
| arena20-Z1K1-2 | K1 | Z1 | 守方 | loss | king_escaped | 90 | 54.88 s | 39.66 s | 20261216 |
| arena20-Z1K2-1 | Z1 | K2 | 守方 | loss | king_escaped | 16 | 7.98 s | 11.28 s | 20261217 |
| arena20-Z1K2-2 | K2 | Z1 | 攻方 | win | king_captured | 29 | 29.07 s | 14.04 s | 20261217 |
| arena20-Z1K3-1 | Z1 | K3 | 守方 | loss | king_escaped | 10 | 4.99 s | 4.61 s | 20261218 |
| arena20-Z1K3-2 | K3 | Z1 | 守方 | loss | king_escaped | 62 | 49.88 s | 28.68 s | 20261218 |
| arena20-Z1K4-1 | Z1 | K4 | 守方 | loss | king_escaped | 8 | 3.99 s | 4.69 s | 20261219 |
| arena20-Z1K4-2 | K4 | Z1 | 守方 | loss | king_escaped | 46 | 38.26 s | 20.98 s | 20261219 |
| arena20-Z1K5-1 | Z1 | K5 | 守方 | loss | king_escaped | 18 | 8.98 s | 10.96 s | 20261220 |
| arena20-Z1K5-2 | K5 | Z1 | 守方 | loss | king_escaped | 38 | 42.22 s | 17.00 s | 20261220 |
| arena20-Z1T1-1 | Z1 | T1 | 守方 | loss | king_escaped | 18 | 9.03 s | 20.42 s | 20261221 |
| arena20-Z1T1-2 | T1 | Z1 | 守方 | loss | king_escaped | 30 | 34.49 s | 12.68 s | 20261221 |
| arena20-Z1T2-1 | Z1 | T2 | 守方 | loss | king_escaped | 14 | 6.98 s | 14.43 s | 20261222 |
| arena20-Z1T2-2 | T2 | Z1 | 平局 | draw | repetition | 5 | 9.31 s | 1.99 s | 20261222 |
| arena20-Z1T3-1 | Z1 | T3 | 攻方 | win | king_captured | 79 | 36.64 s | 58.58 s | 20261223 |
| arena20-Z1T3-2 | T3 | Z1 | 守方 | loss | king_escaped | 30 | 35.21 s | 12.67 s | 20261223 |
| arena20-Z1T4-1 | Z1 | T4 | 守方 | loss | king_escaped | 14 | 6.98 s | 14.07 s | 20261224 |
| arena20-Z1T4-2 | T4 | Z1 | 守方 | loss | king_escaped | 38 | 41.49 s | 17.03 s | 20261224 |
| arena20-Z1T5-1 | Z1 | T5 | 守方 | loss | king_escaped | 14 | 6.98 s | 15.29 s | 20261225 |
| arena20-Z1T5-2 | T5 | Z1 | 守方 | loss | king_escaped | 42 | 48.14 s | 18.69 s | 20261225 |
| arena20-Z1P1-1 | Z1 | P1 | 守方 | loss | king_escaped | 24 | 11.97 s | 13.88 s | 20261226 |
| arena20-Z1P1-2 | P1 | Z1 | 平局 | draw | repetition | 67 | 30.03 s | 32.67 s | 20261226 |
| arena20-Z1P2-1 | Z1 | P2 | 守方 | loss | king_escaped | 38 | 18.95 s | 19.28 s | 20261227 |
| arena20-Z1P2-2 | P2 | Z1 | 守方 | loss | king_escaped | 32 | 19.73 s | 13.49 s | 20261227 |
| arena20-Z1P3-1 | Z1 | P3 | 攻方 | win | king_captured | 37 | 17.00 s | 18.22 s | 20261228 |
| arena20-Z1P3-2 | P3 | Z1 | 守方 | loss | king_escaped | 44 | 24.20 s | 19.96 s | 20261228 |
| arena20-Z1P4-1 | Z1 | P4 | 攻方 | win | king_captured | 37 | 17.08 s | 18.01 s | 20261229 |
| arena20-Z1P4-2 | P4 | Z1 | 守方 | loss | king_escaped | 28 | 18.94 s | 11.99 s | 20261229 |
| arena20-Z1P5-1 | Z1 | P5 | 攻方 | win | king_captured | 37 | 17.07 s | 19.77 s | 20261230 |
| arena20-Z1P5-2 | P5 | Z1 | 守方 | loss | king_escaped | 34 | 21.62 s | 15.00 s | 20261230 |
| arena20-Z2Z3-1 | Z2 | Z3 | 攻方 | win | king_captured | 39 | 18.57 s | 18.03 s | 20261231 |
| arena20-Z2Z3-2 | Z3 | Z2 | 攻方 | win | king_captured | 57 | 26.97 s | 27.92 s | 20261231 |
| arena20-Z2Z4-1 | Z2 | Z4 | 守方 | loss | king_escaped | 18 | 8.97 s | 7.03 s | 20261232 |
| arena20-Z2Z4-2 | Z4 | Z2 | 守方 | loss | king_escaped | 30 | 14.96 s | 13.22 s | 20261232 |
| arena20-Z2Z5-1 | Z2 | Z5 | 攻方 | win | king_captured | 35 | 16.41 s | 16.95 s | 20261233 |
| arena20-Z2Z5-2 | Z5 | Z2 | 守方 | loss | king_escaped | 26 | 13.00 s | 11.21 s | 20261233 |
| arena20-Z2K1-1 | Z2 | K1 | 守方 | loss | king_escaped | 30 | 15.15 s | 20.65 s | 20261234 |
| arena20-Z2K1-2 | K1 | Z2 | 守方 | loss | king_escaped | 36 | 34.84 s | 16.16 s | 20261234 |
| arena20-Z2K2-1 | Z2 | K2 | 守方 | loss | king_escaped | 18 | 8.97 s | 11.29 s | 20261235 |
| arena20-Z2K2-2 | K2 | Z2 | 平局 | draw | repetition | 58 | 50.12 s | 28.95 s | 20261235 |
| arena20-Z2K3-1 | Z2 | K3 | 守方 | loss | king_escaped | 38 | 19.04 s | 28.92 s | 20261236 |
| arena20-Z2K3-2 | K3 | Z2 | 守方 | loss | king_escaped | 40 | 34.82 s | 17.30 s | 20261236 |
| arena20-Z2K4-1 | Z2 | K4 | 守方 | loss | king_escaped | 24 | 11.97 s | 19.76 s | 20261237 |
| arena20-Z2K4-2 | K4 | Z2 | 守方 | loss | king_escaped | 50 | 44.69 s | 23.22 s | 20261237 |
| arena20-Z2K5-1 | Z2 | K5 | 守方 | loss | king_escaped | 24 | 11.97 s | 22.08 s | 20261238 |
| arena20-Z2K5-2 | K5 | Z2 | 攻方 | win | king_captured | 23 | 17.65 s | 10.97 s | 20261238 |
| arena20-Z2T1-1 | Z2 | T1 | 攻方 | win | king_captured | 45 | 21.44 s | 47.74 s | 20261239 |
| arena20-Z2T1-2 | T1 | Z2 | 守方 | loss | king_escaped | 34 | 39.59 s | 15.12 s | 20261239 |
| arena20-Z2T2-1 | Z2 | T2 | 攻方 | win | king_captured | 41 | 19.47 s | 46.16 s | 20261240 |
| arena20-Z2T2-2 | T2 | Z2 | 平局 | draw | repetition | 5 | 9.31 s | 1.99 s | 20261240 |
| arena20-Z2T3-1 | Z2 | T3 | 攻方 | win | king_captured | 35 | 16.55 s | 38.51 s | 20261241 |
| arena20-Z2T3-2 | T3 | Z2 | 守方 | loss | king_escaped | 34 | 40.30 s | 15.18 s | 20261241 |
| arena20-Z2T4-1 | Z2 | T4 | 平局 | draw | repetition | 46 | 22.97 s | 51.07 s | 20261242 |
| arena20-Z2T4-2 | T4 | Z2 | 守方 | loss | king_escaped | 24 | 25.07 s | 10.15 s | 20261242 |
| arena20-Z2T5-1 | Z2 | T5 | 平局 | draw | repetition | 46 | 22.94 s | 53.99 s | 20261243 |
| arena20-Z2T5-2 | T5 | Z2 | 守方 | loss | king_escaped | 24 | 26.01 s | 10.15 s | 20261243 |
| arena20-Z2P1-1 | Z2 | P1 | 攻方 | win | king_captured | 35 | 16.41 s | 16.81 s | 20261244 |
| arena20-Z2P1-2 | P1 | Z2 | 守方 | loss | king_escaped | 20 | 13.92 s | 8.05 s | 20261244 |
| arena20-Z2P2-1 | Z2 | P2 | 守方 | loss | king_escaped | 38 | 18.95 s | 23.57 s | 20261245 |
| arena20-Z2P2-2 | P2 | Z2 | 守方 | loss | king_escaped | 26 | 17.35 s | 11.20 s | 20261245 |
| arena20-Z2P3-1 | Z2 | P3 | 攻方 | win | king_captured | 41 | 19.36 s | 22.37 s | 20261246 |
| arena20-Z2P3-2 | P3 | Z2 | 守方 | loss | king_escaped | 26 | 17.43 s | 11.20 s | 20261246 |
| arena20-Z2P4-1 | Z2 | P4 | 守方 | loss | king_escaped | 38 | 19.06 s | 23.53 s | 20261247 |
| arena20-Z2P4-2 | P4 | Z2 | 守方 | loss | king_escaped | 26 | 17.34 s | 11.21 s | 20261247 |
| arena20-Z2P5-1 | Z2 | P5 | 攻方 | win | king_captured | 45 | 21.24 s | 25.48 s | 20261248 |
| arena20-Z2P5-2 | P5 | Z2 | 守方 | loss | king_escaped | 26 | 17.38 s | 11.20 s | 20261248 |
| arena20-Z3Z4-1 | Z3 | Z4 | 攻方 | win | king_captured | 25 | 10.99 s | 11.97 s | 20261249 |
| arena20-Z3Z4-2 | Z4 | Z3 | 平局 | draw | repetition | 47 | 23.93 s | 22.93 s | 20261249 |
| arena20-Z3Z5-1 | Z3 | Z5 | 攻方 | win | king_captured | 55 | 25.16 s | 26.92 s | 20261250 |
| arena20-Z3Z5-2 | Z5 | Z3 | 守方 | loss | king_escaped | 54 | 27.04 s | 23.99 s | 20261250 |
| arena20-Z3K1-1 | Z3 | K1 | 守方 | loss | king_escaped | 14 | 6.52 s | 8.86 s | 20261251 |
| arena20-Z3K1-2 | K1 | Z3 | 守方 | loss | king_escaped | 142 | 57.79 s | 50.47 s | 20261251 |
| arena20-Z3K2-1 | Z3 | K2 | 守方 | loss | king_escaped | 28 | 13.59 s | 21.08 s | 20261252 |
| arena20-Z3K2-2 | K2 | Z3 | 平局 | draw | repetition | 109 | 57.05 s | 45.31 s | 20261252 |
| arena20-Z3K3-1 | Z3 | K3 | 守方 | loss | king_escaped | 14 | 6.37 s | 9.53 s | 20261253 |
| arena20-Z3K3-2 | K3 | Z3 | 平局 | draw | repetition | 24 | 22.63 s | 11.97 s | 20261253 |
| arena20-Z3K4-1 | Z3 | K4 | 守方 | loss | king_escaped | 32 | 15.46 s | 27.30 s | 20261254 |
| arena20-Z3K4-2 | K4 | Z3 | 守方 | loss | king_escaped | 56 | 47.94 s | 25.96 s | 20261254 |
| arena20-Z3K5-1 | Z3 | K5 | 守方 | loss | king_escaped | 20 | 9.57 s | 14.76 s | 20261255 |
| arena20-Z3K5-2 | K5 | Z3 | 守方 | loss | king_escaped | 102 | 56.00 s | 42.90 s | 20261255 |
| arena20-Z3T1-1 | Z3 | T1 | 攻方 | win | king_captured | 53 | 24.97 s | 53.85 s | 20261256 |
| arena20-Z3T1-2 | T1 | Z3 | 守方 | loss | king_escaped | 62 | 57.42 s | 28.51 s | 20261256 |
| arena20-Z3T2-1 | Z3 | T2 | 攻方 | win | king_captured | 65 | 30.86 s | 57.58 s | 20261257 |
| arena20-Z3T2-2 | T2 | Z3 | 守方 | loss | king_escaped | 28 | 36.16 s | 11.98 s | 20261257 |
| arena20-Z3T3-1 | Z3 | T3 | 攻方 | win | king_captured | 37 | 17.02 s | 39.91 s | 20261258 |
| arena20-Z3T3-2 | T3 | Z3 | 攻方 | win | king_captured | 63 | 57.85 s | 30.02 s | 20261258 |
| arena20-Z3T4-1 | Z3 | T4 | 守方 | loss | king_escaped | 80 | 38.42 s | 56.46 s | 20261259 |
| arena20-Z3T4-2 | T4 | Z3 | 守方 | loss | king_escaped | 60 | 54.17 s | 27.24 s | 20261259 |
| arena20-Z3T5-1 | Z3 | T5 | 攻方 | win | king_captured | 95 | 42.17 s | 58.97 s | 20261260 |
| arena20-Z3T5-2 | T5 | Z3 | 平局 | draw | repetition | 7 | 11.29 s | 2.99 s | 20261260 |
| arena20-Z3P1-1 | Z3 | P1 | 攻方 | win | king_captured | 31 | 13.99 s | 19.74 s | 20261261 |
| arena20-Z3P1-2 | P1 | Z3 | 守方 | loss | king_escaped | 50 | 24.93 s | 22.96 s | 20261261 |
| arena20-Z3P2-1 | Z3 | P2 | 攻方 | win | king_captured | 37 | 16.96 s | 22.79 s | 20261262 |
| arena20-Z3P2-2 | P2 | Z3 | 守方 | loss | king_escaped | 42 | 21.72 s | 18.32 s | 20261262 |
| arena20-Z3P3-1 | Z3 | P3 | 攻方 | win | king_captured | 45 | 20.98 s | 24.53 s | 20261263 |
| arena20-Z3P3-2 | P3 | Z3 | 守方 | loss | king_escaped | 54 | 24.67 s | 25.00 s | 20261263 |
| arena20-Z3P4-1 | Z3 | P4 | 守方 | loss | king_escaped | 28 | 13.43 s | 18.58 s | 20261264 |
| arena20-Z3P4-2 | P4 | Z3 | 守方 | loss | king_escaped | 42 | 21.92 s | 18.34 s | 20261264 |
| arena20-Z3P5-1 | Z3 | P5 | 守方 | loss | king_escaped | 28 | 13.41 s | 19.36 s | 20261265 |
| arena20-Z3P5-2 | P5 | Z3 | 平局 | draw | repetition | 51 | 25.09 s | 24.93 s | 20261265 |
| arena20-Z4Z5-1 | Z4 | Z5 | 守方 | loss | king_escaped | 22 | 11.21 s | 9.22 s | 20261266 |
| arena20-Z4Z5-2 | Z5 | Z4 | 守方 | loss | king_escaped | 30 | 14.96 s | 13.24 s | 20261266 |
| arena20-Z4K1-1 | Z4 | K1 | 守方 | loss | king_escaped | 28 | 13.97 s | 22.78 s | 20261267 |
| arena20-Z4K1-2 | K1 | Z4 | 攻方 | win | king_captured | 23 | 18.98 s | 10.97 s | 20261267 |
| arena20-Z4K2-1 | Z4 | K2 | 守方 | loss | king_escaped | 26 | 12.96 s | 18.15 s | 20261268 |
| arena20-Z4K2-2 | K2 | Z4 | 攻方 | win | king_captured | 15 | 14.17 s | 6.98 s | 20261268 |
| arena20-Z4K3-1 | Z4 | K3 | 守方 | loss | king_escaped | 30 | 14.96 s | 15.56 s | 20261269 |
| arena20-Z4K3-2 | K3 | Z4 | 攻方 | win | king_captured | 27 | 19.79 s | 12.96 s | 20261269 |
| arena20-Z4K4-1 | Z4 | K4 | 守方 | loss | king_escaped | 24 | 11.97 s | 17.71 s | 20261270 |
| arena20-Z4K4-2 | K4 | Z4 | 攻方 | win | king_captured | 45 | 39.39 s | 21.94 s | 20261270 |
| arena20-Z4K5-1 | Z4 | K5 | 守方 | loss | king_escaped | 24 | 11.97 s | 13.83 s | 20261271 |
| arena20-Z4K5-2 | K5 | Z4 | 攻方 | win | king_captured | 23 | 19.54 s | 10.97 s | 20261271 |
| arena20-Z4T1-1 | Z4 | T1 | 守方 | loss | king_escaped | 34 | 16.95 s | 38.60 s | 20261272 |
| arena20-Z4T1-2 | T1 | Z4 | 攻方 | win | king_captured | 25 | 29.21 s | 11.97 s | 20261272 |
| arena20-Z4T2-1 | Z4 | T2 | 守方 | loss | king_escaped | 34 | 16.95 s | 37.04 s | 20261273 |
| arena20-Z4T2-2 | T2 | Z4 | 守方 | loss | king_escaped | 24 | 31.10 s | 10.18 s | 20261273 |
| arena20-Z4T3-1 | Z4 | T3 | 守方 | loss | king_escaped | 26 | 12.96 s | 27.80 s | 20261274 |
| arena20-Z4T3-2 | T3 | Z4 | 攻方 | win | king_captured | 25 | 29.80 s | 11.97 s | 20261274 |
| arena20-Z4T4-1 | Z4 | T4 | 攻方 | win | king_captured | 321 | 57.58 s | 57.07 s | 20261275 |
| arena20-Z4T4-2 | T4 | Z4 | 攻方 | win | king_captured | 47 | 50.15 s | 23.11 s | 20261275 |
| arena20-Z4T5-1 | Z4 | T5 | 守方 | loss | king_escaped | 60 | 29.88 s | 57.18 s | 20261276 |
| arena20-Z4T5-2 | T5 | Z4 | 平局 | draw | repetition | 21 | 29.37 s | 9.97 s | 20261276 |
| arena20-Z4P1-1 | Z4 | P1 | 平局 | draw | repetition | 23 | 10.98 s | 16.19 s | 20261277 |
| arena20-Z4P1-2 | P1 | Z4 | 守方 | loss | king_escaped | 20 | 13.95 s | 8.23 s | 20261277 |
| arena20-Z4P2-1 | Z4 | P2 | 攻方 | win | king_captured | 47 | 22.37 s | 26.02 s | 20261278 |
| arena20-Z4P2-2 | P2 | Z4 | 守方 | loss | king_escaped | 14 | 9.18 s | 5.41 s | 20261278 |
| arena20-Z4P3-1 | Z4 | P3 | 守方 | loss | king_escaped | 24 | 11.97 s | 15.18 s | 20261279 |
| arena20-Z4P3-2 | P3 | Z4 | 守方 | loss | king_escaped | 14 | 9.21 s | 5.34 s | 20261279 |
| arena20-Z4P4-1 | Z4 | P4 | 平局 | draw | repetition | 95 | 42.77 s | 29.53 s | 20261280 |
| arena20-Z4P4-2 | P4 | Z4 | 守方 | loss | king_escaped | 14 | 9.25 s | 5.34 s | 20261280 |
| arena20-Z4P5-1 | Z4 | P5 | 攻方 | win | king_captured | 47 | 22.34 s | 26.20 s | 20261281 |
| arena20-Z4P5-2 | P5 | Z4 | 守方 | loss | king_escaped | 14 | 9.11 s | 5.35 s | 20261281 |
| arena20-Z5K1-1 | Z5 | K1 | 守方 | loss | king_escaped | 16 | 7.98 s | 8.91 s | 20261282 |
| arena20-Z5K1-2 | K1 | Z5 | 攻方 | win | king_captured | 25 | 21.04 s | 11.97 s | 20261282 |
| arena20-Z5K2-1 | Z5 | K2 | 守方 | loss | king_escaped | 22 | 10.97 s | 16.98 s | 20261283 |
| arena20-Z5K2-2 | K2 | Z5 | 攻方 | win | king_captured | 37 | 33.92 s | 17.95 s | 20261283 |
| arena20-Z5K3-1 | Z5 | K3 | 攻方 | win | king_captured | 81 | 37.64 s | 54.48 s | 20261284 |
| arena20-Z5K3-2 | K3 | Z5 | 攻方 | win | king_captured | 35 | 26.28 s | 16.95 s | 20261284 |
| arena20-Z5K4-1 | Z5 | K4 | 守方 | loss | king_escaped | 32 | 15.96 s | 25.45 s | 20261285 |
| arena20-Z5K4-2 | K4 | Z5 | 攻方 | win | king_captured | 37 | 34.29 s | 17.95 s | 20261285 |
| arena20-Z5K5-1 | Z5 | K5 | 守方 | loss | king_escaped | 14 | 6.98 s | 3.86 s | 20261286 |
| arena20-Z5K5-2 | K5 | Z5 | 攻方 | win | king_captured | 27 | 19.88 s | 12.96 s | 20261286 |
| arena20-Z5T1-1 | Z5 | T1 | 守方 | loss | king_escaped | 28 | 13.96 s | 30.91 s | 20261287 |
| arena20-Z5T1-2 | T1 | Z5 | 守方 | loss | king_escaped | 20 | 23.04 s | 8.11 s | 20261287 |
| arena20-Z5T2-1 | Z5 | T2 | 守方 | loss | king_escaped | 30 | 14.96 s | 34.02 s | 20261288 |
| arena20-Z5T2-2 | T2 | Z5 | 守方 | loss | king_escaped | 48 | 54.08 s | 22.00 s | 20261288 |
| arena20-Z5T3-1 | Z5 | T3 | 守方 | loss | king_escaped | 28 | 13.96 s | 29.90 s | 20261289 |
| arena20-Z5T3-2 | T3 | Z5 | 守方 | loss | king_escaped | 20 | 22.91 s | 8.10 s | 20261289 |
| arena20-Z5T4-1 | Z5 | T4 | 守方 | loss | king_escaped | 46 | 22.94 s | 48.63 s | 20261290 |
| arena20-Z5T4-2 | T4 | Z5 | 守方 | loss | king_escaped | 42 | 47.67 s | 19.08 s | 20261290 |
| arena20-Z5T5-1 | Z5 | T5 | 守方 | loss | king_escaped | 46 | 23.08 s | 52.03 s | 20261291 |
| arena20-Z5T5-2 | T5 | Z5 | 守方 | loss | king_escaped | 50 | 54.68 s | 23.00 s | 20261291 |
| arena20-Z5P1-1 | Z5 | P1 | 守方 | loss | king_escaped | 70 | 34.36 s | 29.31 s | 20261292 |
| arena20-Z5P1-2 | P1 | Z5 | 守方 | loss | king_escaped | 16 | 9.84 s | 6.18 s | 20261292 |
| arena20-Z5P2-1 | Z5 | P2 | 守方 | loss | king_escaped | 28 | 13.96 s | 18.39 s | 20261293 |
| arena20-Z5P2-2 | P2 | Z5 | 守方 | loss | king_escaped | 16 | 9.24 s | 6.18 s | 20261293 |
| arena20-Z5P3-1 | Z5 | P3 | 守方 | loss | king_escaped | 28 | 13.96 s | 18.09 s | 20261294 |
| arena20-Z5P3-2 | P3 | Z5 | 守方 | loss | king_escaped | 16 | 9.28 s | 6.20 s | 20261294 |
| arena20-Z5P4-1 | Z5 | P4 | 守方 | loss | king_escaped | 28 | 13.96 s | 18.45 s | 20261295 |
| arena20-Z5P4-2 | P4 | Z5 | 守方 | loss | king_escaped | 16 | 9.71 s | 6.26 s | 20261295 |
| arena20-Z5P5-1 | Z5 | P5 | 守方 | loss | king_escaped | 46 | 22.94 s | 27.03 s | 20261296 |
| arena20-Z5P5-2 | P5 | Z5 | 守方 | loss | king_escaped | 16 | 9.52 s | 6.23 s | 20261296 |
| arena20-K1K2-1 | K1 | K2 | 守方 | loss | king_escaped | 28 | 28.18 s | 19.65 s | 20261297 |
| arena20-K1K2-2 | K2 | K1 | 守方 | loss | king_escaped | 44 | 42.08 s | 36.95 s | 20261297 |
| arena20-K1K3-1 | K1 | K3 | 攻方 | win | king_captured | 61 | 48.48 s | 47.55 s | 20261298 |
| arena20-K1K3-2 | K3 | K1 | 守方 | loss | king_escaped | 34 | 33.47 s | 28.64 s | 20261298 |
| arena20-K1K4-1 | K1 | K4 | 攻方 | win | king_captured | 49 | 41.19 s | 44.69 s | 20261299 |
| arena20-K1K4-2 | K4 | K1 | 守方 | loss | king_escaped | 52 | 44.81 s | 42.35 s | 20261299 |
| arena20-K1K5-1 | K1 | K5 | 守方 | loss | king_escaped | 64 | 49.77 s | 46.17 s | 20261300 |
| arena20-K1K5-2 | K5 | K1 | 守方 | loss | king_escaped | 24 | 28.16 s | 17.39 s | 20261300 |
| arena20-K1T1-1 | K1 | T1 | 攻方 | win | king_captured | 103 | 55.91 s | 58.98 s | 20261301 |
| arena20-K1T1-2 | T1 | K1 | 守方 | loss | king_escaped | 34 | 38.52 s | 26.73 s | 20261301 |
| arena20-K1T2-1 | K1 | T2 | 攻方 | win | king_captured | 59 | 46.13 s | 56.80 s | 20261302 |
| arena20-K1T2-2 | T2 | K1 | 守方 | loss | king_escaped | 16 | 20.90 s | 12.97 s | 20261302 |
| arena20-K1T3-1 | K1 | T3 | 守方 | loss | king_escaped | 90 | 54.66 s | 58.90 s | 20261303 |
| arena20-K1T3-2 | T3 | K1 | 守方 | loss | king_escaped | 34 | 39.49 s | 28.34 s | 20261303 |
| arena20-K1T4-1 | K1 | T4 | 攻方 | win | king_captured | 63 | 48.97 s | 55.06 s | 20261304 |
| arena20-K1T4-2 | T4 | K1 | 守方 | loss | king_escaped | 16 | 16.59 s | 8.88 s | 20261304 |
| arena20-K1T5-1 | K1 | T5 | 攻方 | win | king_captured | 59 | 48.06 s | 57.24 s | 20261305 |
| arena20-K1T5-2 | T5 | K1 | 守方 | loss | king_escaped | 20 | 24.84 s | 15.48 s | 20261305 |
| arena20-K1P1-1 | K1 | P1 | 攻方 | win | king_captured | 43 | 36.68 s | 19.19 s | 20261306 |
| arena20-K1P1-2 | P1 | K1 | 守方 | loss | king_escaped | 16 | 9.45 s | 8.82 s | 20261306 |
| arena20-K1P2-1 | K1 | P2 | 攻方 | win | king_captured | 109 | 56.21 s | 22.39 s | 20261307 |
| arena20-K1P2-2 | P2 | K1 | 守方 | loss | king_escaped | 16 | 9.09 s | 8.82 s | 20261307 |
| arena20-K1P3-1 | K1 | P3 | 攻方 | win | king_captured | 43 | 36.45 s | 19.64 s | 20261308 |
| arena20-K1P3-2 | P3 | K1 | 守方 | loss | king_escaped | 16 | 9.27 s | 8.82 s | 20261308 |
| arena20-K1P4-1 | K1 | P4 | 攻方 | win | king_captured | 89 | 54.67 s | 21.20 s | 20261309 |
| arena20-K1P4-2 | P4 | K1 | 守方 | loss | king_escaped | 16 | 9.07 s | 8.82 s | 20261309 |
| arena20-K1P5-1 | K1 | P5 | 攻方 | win | king_captured | 53 | 43.57 s | 20.04 s | 20261310 |
| arena20-K1P5-2 | P5 | K1 | 守方 | loss | king_escaped | 16 | 9.16 s | 8.82 s | 20261310 |
| arena20-K2K3-1 | K2 | K3 | 攻方 | win | king_captured | 35 | 33.58 s | 32.97 s | 20261311 |
| arena20-K2K3-2 | K3 | K2 | 守方 | loss | king_escaped | 22 | 22.52 s | 15.88 s | 20261311 |
| arena20-K2K4-1 | K2 | K4 | 攻方 | win | king_captured | 33 | 34.65 s | 30.94 s | 20261312 |
| arena20-K2K4-2 | K4 | K2 | 守方 | loss | king_escaped | 38 | 37.52 s | 37.82 s | 20261312 |
| arena20-K2K5-1 | K2 | K5 | 攻方 | win | king_captured | 47 | 43.38 s | 46.92 s | 20261313 |
| arena20-K2K5-2 | K5 | K2 | 守方 | loss | king_escaped | 58 | 48.93 s | 46.60 s | 20261313 |
| arena20-K2T1-1 | K2 | T1 | 攻方 | win | king_captured | 41 | 45.76 s | 46.25 s | 20261314 |
| arena20-K2T1-2 | T1 | K2 | 守方 | loss | king_escaped | 30 | 34.97 s | 21.33 s | 20261314 |
| arena20-K2T2-1 | K2 | T2 | 攻方 | win | king_captured | 47 | 49.96 s | 51.45 s | 20261315 |
| arena20-K2T2-2 | T2 | K2 | 守方 | loss | king_escaped | 20 | 26.29 s | 12.60 s | 20261315 |
| arena20-K2T3-1 | K2 | T3 | 攻方 | win | king_captured | 65 | 53.67 s | 57.27 s | 20261316 |
| arena20-K2T3-2 | T3 | K2 | 守方 | loss | king_escaped | 34 | 37.31 s | 23.19 s | 20261316 |
| arena20-K2T4-1 | K2 | T4 | 守方 | loss | king_escaped | 52 | 51.27 s | 52.58 s | 20261317 |
| arena20-K2T4-2 | T4 | K2 | 守方 | loss | king_escaped | 20 | 20.89 s | 9.25 s | 20261317 |
| arena20-K2T5-1 | K2 | T5 | 攻方 | win | king_captured | 43 | 47.54 s | 48.32 s | 20261318 |
| arena20-K2T5-2 | T5 | K2 | 守方 | loss | king_escaped | 18 | 20.60 s | 9.03 s | 20261318 |
| arena20-K2P1-1 | K2 | P1 | 攻方 | win | king_captured | 19 | 15.42 s | 11.53 s | 20261319 |
| arena20-K2P1-2 | P1 | K2 | 守方 | loss | king_escaped | 16 | 9.62 s | 5.35 s | 20261319 |
| arena20-K2P2-1 | K2 | P2 | 攻方 | win | king_captured | 19 | 16.00 s | 11.51 s | 20261320 |
| arena20-K2P2-2 | P2 | K2 | 守方 | loss | king_escaped | 16 | 9.61 s | 5.35 s | 20261320 |
| arena20-K2P3-1 | K2 | P3 | 攻方 | win | king_captured | 39 | 41.36 s | 17.46 s | 20261321 |
| arena20-K2P3-2 | P3 | K2 | 守方 | loss | king_escaped | 16 | 9.48 s | 5.35 s | 20261321 |
| arena20-K2P4-1 | K2 | P4 | 攻方 | win | king_captured | 41 | 42.03 s | 17.51 s | 20261322 |
| arena20-K2P4-2 | P4 | K2 | 守方 | loss | king_escaped | 16 | 9.56 s | 5.35 s | 20261322 |
| arena20-K2P5-1 | K2 | P5 | 攻方 | win | king_captured | 35 | 38.76 s | 17.21 s | 20261323 |
| arena20-K2P5-2 | P5 | K2 | 守方 | loss | king_escaped | 16 | 9.83 s | 5.36 s | 20261323 |
| arena20-K3K4-1 | K3 | K4 | 守方 | loss | king_escaped | 50 | 42.94 s | 39.48 s | 20261324 |
| arena20-K3K4-2 | K4 | K3 | 守方 | loss | king_escaped | 22 | 21.66 s | 9.78 s | 20261324 |
| arena20-K3K5-1 | K3 | K5 | 攻方 | win | king_captured | 53 | 40.92 s | 46.41 s | 20261325 |
| arena20-K3K5-2 | K5 | K3 | 守方 | loss | king_escaped | 88 | 53.80 s | 53.16 s | 20261325 |
| arena20-K3T1-1 | K3 | T1 | 攻方 | win | king_captured | 71 | 48.95 s | 58.34 s | 20261326 |
| arena20-K3T1-2 | T1 | K3 | 守方 | loss | king_escaped | 38 | 42.60 s | 31.59 s | 20261326 |
| arena20-K3T2-1 | K3 | T2 | 攻方 | win | king_captured | 83 | 54.36 s | 58.84 s | 20261327 |
| arena20-K3T2-2 | T2 | K3 | 攻方 | win | king_captured | 39 | 46.63 s | 34.23 s | 20261327 |
| arena20-K3T3-1 | K3 | T3 | 守方 | loss | king_escaped | 46 | 43.21 s | 50.88 s | 20261328 |
| arena20-K3T3-2 | T3 | K3 | 守方 | loss | king_escaped | 56 | 55.44 s | 39.98 s | 20261328 |
| arena20-K3T4-1 | K3 | T4 | 守方 | loss | king_escaped | 24 | 22.87 s | 26.23 s | 20261329 |
| arena20-K3T4-2 | T4 | K3 | 守方 | loss | king_escaped | 30 | 33.52 s | 23.05 s | 20261329 |
| arena20-K3T5-1 | K3 | T5 | 攻方 | win | king_captured | 87 | 53.88 s | 58.91 s | 20261330 |
| arena20-K3T5-2 | T5 | K3 | 守方 | loss | king_escaped | 38 | 45.10 s | 31.62 s | 20261330 |
| arena20-K3P1-1 | K3 | P1 | 攻方 | win | king_captured | 71 | 51.99 s | 19.30 s | 20261331 |
| arena20-K3P1-2 | P1 | K3 | 守方 | loss | king_escaped | 8 | 4.80 s | 3.71 s | 20261331 |
| arena20-K3P2-1 | K3 | P2 | 平局 | draw | repetition | 42 | 34.45 s | 21.18 s | 20261332 |
| arena20-K3P2-2 | P2 | K3 | 守方 | loss | king_escaped | 16 | 9.73 s | 14.82 s | 20261332 |
| arena20-K3P3-1 | K3 | P3 | 守方 | loss | king_escaped | 44 | 40.03 s | 19.04 s | 20261333 |
| arena20-K3P3-2 | P3 | K3 | 守方 | loss | king_escaped | 20 | 12.93 s | 14.09 s | 20261333 |
| arena20-K3P4-1 | K3 | P4 | 平局 | draw | repetition | 22 | 20.75 s | 13.97 s | 20261334 |
| arena20-K3P4-2 | P4 | K3 | 守方 | loss | king_escaped | 26 | 16.65 s | 14.02 s | 20261334 |
| arena20-K3P5-1 | K3 | P5 | 平局 | draw | repetition | 58 | 44.66 s | 20.55 s | 20261335 |
| arena20-K3P5-2 | P5 | K3 | 守方 | loss | king_escaped | 24 | 14.98 s | 20.00 s | 20261335 |
| arena20-K4K5-1 | K4 | K5 | 攻方 | win | king_captured | 79 | 53.28 s | 52.93 s | 20261336 |
| arena20-K4K5-2 | K5 | K4 | 守方 | loss | king_escaped | 32 | 39.89 s | 27.39 s | 20261336 |
| arena20-K4T1-1 | K4 | T1 | 守方 | loss | king_escaped | 78 | 53.22 s | 58.66 s | 20261337 |
| arena20-K4T1-2 | T1 | K4 | 守方 | loss | king_escaped | 24 | 24.77 s | 17.62 s | 20261337 |
| arena20-K4T2-1 | K4 | T2 | 守方 | loss | king_escaped | 72 | 52.93 s | 58.44 s | 20261338 |
| arena20-K4T2-2 | T2 | K4 | 守方 | loss | king_escaped | 24 | 31.21 s | 19.63 s | 20261338 |
| arena20-K4T3-1 | K4 | T3 | 守方 | loss | king_escaped | 72 | 51.73 s | 58.44 s | 20261339 |
| arena20-K4T3-2 | T3 | K4 | 守方 | loss | king_escaped | 24 | 24.36 s | 17.62 s | 20261339 |
| arena20-K4T4-1 | K4 | T4 | 攻方 | win | king_captured | 45 | 37.82 s | 47.10 s | 20261340 |
| arena20-K4T4-2 | T4 | K4 | 守方 | loss | king_escaped | 34 | 39.08 s | 27.76 s | 20261340 |
| arena20-K4T5-1 | K4 | T5 | 攻方 | win | king_captured | 51 | 42.50 s | 54.86 s | 20261341 |
| arena20-K4T5-2 | T5 | K4 | 守方 | loss | king_escaped | 34 | 41.55 s | 27.74 s | 20261341 |
| arena20-K4P1-1 | K4 | P1 | 守方 | loss | king_escaped | 38 | 37.54 s | 19.15 s | 20261342 |
| arena20-K4P1-2 | P1 | K4 | 守方 | loss | king_escaped | 30 | 17.21 s | 25.45 s | 20261342 |
| arena20-K4P2-1 | K4 | P2 | 守方 | loss | king_escaped | 48 | 44.69 s | 19.60 s | 20261343 |
| arena20-K4P2-2 | P2 | K4 | 守方 | loss | king_escaped | 44 | 19.10 s | 37.57 s | 20261343 |
| arena20-K4P3-1 | K4 | P3 | 守方 | loss | king_escaped | 62 | 46.26 s | 20.26 s | 20261344 |
| arena20-K4P3-2 | P3 | K4 | 守方 | loss | king_escaped | 38 | 19.39 s | 31.44 s | 20261344 |
| arena20-K4P4-1 | K4 | P4 | 守方 | loss | king_escaped | 76 | 53.45 s | 20.38 s | 20261345 |
| arena20-K4P4-2 | P4 | K4 | 守方 | loss | king_escaped | 44 | 18.89 s | 37.60 s | 20261345 |
| arena20-K4P5-1 | K4 | P5 | 守方 | loss | king_escaped | 68 | 48.27 s | 20.58 s | 20261346 |
| arena20-K4P5-2 | P5 | K4 | 守方 | loss | king_escaped | 44 | 19.21 s | 37.57 s | 20261346 |
| arena20-K5T1-1 | K5 | T1 | 守方 | loss | king_escaped | 18 | 22.86 s | 18.20 s | 20261347 |
| arena20-K5T1-2 | T1 | K5 | 守方 | loss | king_escaped | 18 | 18.91 s | 12.21 s | 20261347 |
| arena20-K5T2-1 | K5 | T2 | 守方 | loss | king_escaped | 18 | 22.87 s | 18.13 s | 20261348 |
| arena20-K5T2-2 | T2 | K5 | 守方 | loss | king_escaped | 14 | 18.10 s | 5.53 s | 20261348 |
| arena20-K5T3-1 | K5 | T3 | 平局 | draw | repetition | 89 | 49.26 s | 58.94 s | 20261349 |
| arena20-K5T3-2 | T3 | K5 | 守方 | loss | king_escaped | 18 | 20.87 s | 12.22 s | 20261349 |
| arena20-K5T4-1 | K5 | T4 | 攻方 | win | king_captured | 65 | 47.92 s | 55.26 s | 20261350 |
| arena20-K5T4-2 | T4 | K5 | 守方 | loss | king_escaped | 20 | 21.23 s | 9.04 s | 20261350 |
| arena20-K5T5-1 | K5 | T5 | 攻方 | win | king_captured | 95 | 57.37 s | 58.96 s | 20261351 |
| arena20-K5T5-2 | T5 | K5 | 守方 | loss | king_escaped | 20 | 22.86 s | 11.64 s | 20261351 |
| arena20-K5P1-1 | K5 | P1 | 守方 | loss | king_escaped | 36 | 35.66 s | 18.44 s | 20261352 |
| arena20-K5P1-2 | P1 | K5 | 守方 | loss | king_escaped | 16 | 10.38 s | 5.53 s | 20261352 |
| arena20-K5P2-1 | K5 | P2 | 守方 | loss | king_escaped | 112 | 57.69 s | 23.88 s | 20261353 |
| arena20-K5P2-2 | P2 | K5 | 守方 | loss | king_escaped | 16 | 9.79 s | 5.53 s | 20261353 |
| arena20-K5P3-1 | K5 | P3 | 守方 | loss | king_escaped | 94 | 56.67 s | 20.44 s | 20261354 |
| arena20-K5P3-2 | P3 | K5 | 守方 | loss | king_escaped | 16 | 9.94 s | 5.53 s | 20261354 |
| arena20-K5P4-1 | K5 | P4 | 攻方 | win | king_captured | 61 | 47.31 s | 18.94 s | 20261355 |
| arena20-K5P4-2 | P4 | K5 | 守方 | loss | king_escaped | 16 | 9.69 s | 5.53 s | 20261355 |
| arena20-K5P5-1 | K5 | P5 | 守方 | loss | king_escaped | 120 | 57.92 s | 21.06 s | 20261356 |
| arena20-K5P5-2 | P5 | K5 | 守方 | loss | king_escaped | 16 | 10.02 s | 5.53 s | 20261356 |
| arena20-T1T2-1 | T1 | T2 | 守方 | loss | king_escaped | 30 | 35.22 s | 34.05 s | 20261357 |
| arena20-T1T2-2 | T2 | T1 | 守方 | loss | king_escaped | 28 | 35.67 s | 33.68 s | 20261357 |
| arena20-T1T3-1 | T1 | T3 | 守方 | loss | king_escaped | 24 | 28.38 s | 26.39 s | 20261358 |
| arena20-T1T3-2 | T3 | T1 | 守方 | loss | king_escaped | 58 | 56.85 s | 56.66 s | 20261358 |
| arena20-T1T4-1 | T1 | T4 | 守方 | loss | king_escaped | 70 | 58.07 s | 55.79 s | 20261359 |
| arena20-T1T4-2 | T4 | T1 | 守方 | loss | king_escaped | 20 | 23.82 s | 23.58 s | 20261359 |
| arena20-T1T5-1 | T1 | T5 | 守方 | loss | king_escaped | 30 | 32.64 s | 35.64 s | 20261360 |
| arena20-T1T5-2 | T5 | T1 | 守方 | loss | king_escaped | 20 | 24.90 s | 23.59 s | 20261360 |
| arena20-T1P1-1 | T1 | P1 | 守方 | loss | king_escaped | 22 | 24.20 s | 8.87 s | 20261361 |
| arena20-T1P1-2 | P1 | T1 | 守方 | loss | king_escaped | 30 | 14.02 s | 31.67 s | 20261361 |
| arena20-T1P2-1 | T1 | P2 | 攻方 | win | king_captured | 39 | 45.48 s | 11.44 s | 20261362 |
| arena20-T1P2-2 | P2 | T1 | 守方 | loss | king_escaped | 16 | 9.76 s | 15.50 s | 20261362 |
| arena20-T1P3-1 | T1 | P3 | 攻方 | win | king_captured | 39 | 45.31 s | 10.59 s | 20261363 |
| arena20-T1P3-2 | P3 | T1 | 守方 | loss | king_escaped | 16 | 9.29 s | 15.51 s | 20261363 |
| arena20-T1P4-1 | T1 | P4 | 攻方 | win | king_captured | 39 | 45.51 s | 11.32 s | 20261364 |
| arena20-T1P4-2 | P4 | T1 | 守方 | loss | king_escaped | 16 | 9.84 s | 15.52 s | 20261364 |
| arena20-T1P5-1 | T1 | P5 | 攻方 | win | king_captured | 39 | 45.59 s | 11.13 s | 20261365 |
| arena20-T1P5-2 | P5 | T1 | 守方 | loss | king_escaped | 16 | 9.76 s | 14.74 s | 20261365 |
| arena20-T2T3-1 | T2 | T3 | 平局 | draw | repetition | 15 | 23.36 s | 19.70 s | 20261366 |
| arena20-T2T3-2 | T3 | T2 | 守方 | loss | king_escaped | 30 | 35.45 s | 34.17 s | 20261366 |
| arena20-T2T4-1 | T2 | T4 | 平局 | draw | repetition | 62 | 57.72 s | 55.10 s | 20261367 |
| arena20-T2T4-2 | T4 | T2 | 守方 | loss | king_escaped | 26 | 29.36 s | 27.82 s | 20261367 |
| arena20-T2T5-1 | T2 | T5 | 攻方 | win | king_captured | 61 | 57.61 s | 57.23 s | 20261368 |
| arena20-T2T5-2 | T5 | T2 | 守方 | loss | king_escaped | 24 | 25.92 s | 26.21 s | 20261368 |
| arena20-T2P1-1 | T2 | P1 | 平局 | draw | repetition | 19 | 28.09 s | 10.90 s | 20261369 |
| arena20-T2P1-2 | P1 | T2 | 守方 | loss | king_escaped | 30 | 14.06 s | 32.51 s | 20261369 |
| arena20-T2P2-1 | T2 | P2 | 平局 | draw | repetition | 7 | 11.90 s | 4.11 s | 20261370 |
| arena20-T2P2-2 | P2 | T2 | 守方 | loss | king_escaped | 16 | 9.55 s | 15.69 s | 20261370 |
| arena20-T2P3-1 | T2 | P3 | 平局 | draw | repetition | 7 | 11.96 s | 4.11 s | 20261371 |
| arena20-T2P3-2 | P3 | T2 | 守方 | loss | king_escaped | 16 | 9.44 s | 14.62 s | 20261371 |
| arena20-T2P4-1 | T2 | P4 | 平局 | draw | repetition | 7 | 11.89 s | 4.37 s | 20261372 |
| arena20-T2P4-2 | P4 | T2 | 守方 | loss | king_escaped | 16 | 9.91 s | 14.54 s | 20261372 |
| arena20-T2P5-1 | T2 | P5 | 平局 | draw | repetition | 7 | 11.90 s | 4.26 s | 20261373 |
| arena20-T2P5-2 | P5 | T2 | 守方 | loss | king_escaped | 16 | 9.59 s | 14.38 s | 20261373 |
| arena20-T3T4-1 | T3 | T4 | 守方 | loss | king_escaped | 24 | 25.56 s | 27.14 s | 20261374 |
| arena20-T3T4-2 | T4 | T3 | 攻方 | win | king_captured | 65 | 55.39 s | 57.74 s | 20261374 |
| arena20-T3T5-1 | T3 | T5 | 守方 | loss | king_escaped | 24 | 25.45 s | 28.40 s | 20261375 |
| arena20-T3T5-2 | T5 | T3 | 守方 | loss | king_escaped | 26 | 30.47 s | 28.99 s | 20261375 |
| arena20-T3P1-1 | T3 | P1 | 守方 | loss | king_escaped | 22 | 24.02 s | 7.96 s | 20261376 |
| arena20-T3P1-2 | P1 | T3 | 守方 | loss | king_escaped | 94 | 15.94 s | 58.96 s | 20261376 |
| arena20-T3P2-1 | T3 | P2 | 攻方 | win | king_captured | 39 | 45.01 s | 11.04 s | 20261377 |
| arena20-T3P2-2 | P2 | T3 | 守方 | loss | king_escaped | 26 | 12.03 s | 31.48 s | 20261377 |
| arena20-T3P3-1 | T3 | P3 | 攻方 | win | king_captured | 39 | 45.09 s | 10.11 s | 20261378 |
| arena20-T3P3-2 | P3 | T3 | 守方 | loss | king_escaped | 34 | 12.18 s | 38.38 s | 20261378 |
| arena20-T3P4-1 | T3 | P4 | 攻方 | win | king_captured | 39 | 44.98 s | 11.05 s | 20261379 |
| arena20-T3P4-2 | P4 | T3 | 守方 | loss | king_escaped | 26 | 12.93 s | 31.34 s | 20261379 |
| arena20-T3P5-1 | T3 | P5 | 攻方 | win | king_captured | 41 | 45.93 s | 11.82 s | 20261380 |
| arena20-T3P5-2 | P5 | T3 | 守方 | loss | king_escaped | 26 | 12.61 s | 31.34 s | 20261380 |
| arena20-T4T5-1 | T4 | T5 | 守方 | loss | king_escaped | 20 | 21.75 s | 23.24 s | 20261381 |
| arena20-T4T5-2 | T5 | T4 | 守方 | loss | king_escaped | 44 | 48.28 s | 47.11 s | 20261381 |
| arena20-T4P1-1 | T4 | P1 | 攻方 | win | king_captured | 39 | 43.93 s | 14.96 s | 20261382 |
| arena20-T4P1-2 | P1 | T4 | 守方 | loss | king_escaped | 30 | 14.44 s | 34.31 s | 20261382 |
| arena20-T4P2-1 | T4 | P2 | 攻方 | win | king_captured | 33 | 38.14 s | 9.41 s | 20261383 |
| arena20-T4P2-2 | P2 | T4 | 守方 | loss | king_escaped | 34 | 15.12 s | 38.45 s | 20261383 |
| arena20-T4P3-1 | T4 | P3 | 攻方 | win | king_captured | 31 | 36.17 s | 9.30 s | 20261384 |
| arena20-T4P3-2 | P3 | T4 | 守方 | loss | king_escaped | 32 | 14.76 s | 36.42 s | 20261384 |
| arena20-T4P4-1 | T4 | P4 | 攻方 | win | king_captured | 33 | 38.21 s | 9.58 s | 20261385 |
| arena20-T4P4-2 | P4 | T4 | 守方 | loss | king_escaped | 34 | 15.09 s | 38.30 s | 20261385 |
| arena20-T4P5-1 | T4 | P5 | 攻方 | win | king_captured | 33 | 38.12 s | 9.42 s | 20261386 |
| arena20-T4P5-2 | P5 | T4 | 守方 | loss | king_escaped | 34 | 15.21 s | 38.38 s | 20261386 |
| arena20-T5P1-1 | T5 | P1 | 平局 | draw | repetition | 31 | 41.72 s | 12.33 s | 20261387 |
| arena20-T5P1-2 | P1 | T5 | 守方 | loss | king_escaped | 30 | 14.20 s | 35.51 s | 20261387 |
| arena20-T5P2-1 | T5 | P2 | 攻方 | win | king_captured | 33 | 40.06 s | 9.46 s | 20261388 |
| arena20-T5P2-2 | P2 | T5 | 守方 | loss | king_escaped | 34 | 14.63 s | 40.45 s | 20261388 |
| arena20-T5P3-1 | T5 | P3 | 攻方 | win | king_captured | 31 | 37.86 s | 9.14 s | 20261389 |
| arena20-T5P3-2 | P3 | T5 | 守方 | loss | king_escaped | 34 | 14.54 s | 40.47 s | 20261389 |
| arena20-T5P4-1 | T5 | P4 | 攻方 | win | king_captured | 33 | 40.07 s | 9.36 s | 20261390 |
| arena20-T5P4-2 | P4 | T5 | 守方 | loss | king_escaped | 34 | 14.68 s | 40.49 s | 20261390 |
| arena20-T5P5-1 | T5 | P5 | 攻方 | win | king_captured | 33 | 40.06 s | 9.38 s | 20261391 |
| arena20-T5P5-2 | P5 | T5 | 守方 | loss | king_escaped | 34 | 14.57 s | 40.05 s | 20261391 |
| arena20-P1P2-1 | P1 | P2 | 攻方 | win | king_captured | 85 | 22.03 s | 35.18 s | 20261392 |
| arena20-P1P2-2 | P2 | P1 | 守方 | loss | king_escaped | 50 | 22.81 s | 26.79 s | 20261392 |
| arena20-P1P3-1 | P1 | P3 | 攻方 | win | king_captured | 97 | 22.23 s | 35.87 s | 20261393 |
| arena20-P1P3-2 | P3 | P1 | 守方 | loss | king_escaped | 28 | 13.22 s | 17.28 s | 20261393 |
| arena20-P1P4-1 | P1 | P4 | 攻方 | win | king_captured | 85 | 22.18 s | 35.03 s | 20261394 |
| arena20-P1P4-2 | P4 | P1 | 攻方 | win | king_captured | 33 | 15.98 s | 19.18 s | 20261394 |
| arena20-P1P5-1 | P1 | P5 | 攻方 | win | king_captured | 85 | 21.97 s | 35.23 s | 20261395 |
| arena20-P1P5-2 | P5 | P1 | 攻方 | win | king_captured | 53 | 22.82 s | 25.60 s | 20261395 |
| arena20-P2P3-1 | P2 | P3 | 平局 | draw | repetition | 88 | 19.70 s | 37.78 s | 20261396 |
| arena20-P2P3-2 | P3 | P2 | 守方 | loss | king_escaped | 52 | 23.22 s | 27.46 s | 20261396 |
| arena20-P2P4-1 | P2 | P4 | 攻方 | win | king_captured | 93 | 19.60 s | 38.05 s | 20261397 |
| arena20-P2P4-2 | P4 | P2 | 攻方 | win | king_captured | 53 | 22.52 s | 25.73 s | 20261397 |
| arena20-P2P5-1 | P2 | P5 | 攻方 | win | king_captured | 93 | 19.64 s | 37.99 s | 20261398 |
| arena20-P2P5-2 | P5 | P2 | 守方 | loss | king_escaped | 22 | 11.85 s | 14.71 s | 20261398 |
| arena20-P3P4-1 | P3 | P4 | 守方 | loss | king_escaped | 78 | 19.90 s | 35.84 s | 20261399 |
| arena20-P3P4-2 | P4 | P3 | 守方 | loss | king_escaped | 22 | 11.63 s | 14.18 s | 20261399 |
| arena20-P3P5-1 | P3 | P5 | 守方 | loss | king_escaped | 78 | 19.81 s | 36.20 s | 20261400 |
| arena20-P3P5-2 | P5 | P3 | 守方 | loss | king_escaped | 24 | 13.50 s | 16.14 s | 20261400 |
| arena20-P4P5-1 | P4 | P5 | 守方 | loss | king_escaped | 84 | 19.57 s | 37.44 s | 20261401 |
| arena20-P4P5-2 | P5 | P4 | 守方 | loss | king_escaped | 22 | 11.74 s | 14.62 s | 20261401 |

## 结束原因统计

| 结束原因 | 局数 | 说明 |
|---|---|---|
| `king_captured` | 106 | 王被吃，攻方胜 |
| `king_escaped` | 244 | 王到边格，守方胜 |
| `repetition` | 30 | 重复局面，平局 |

> 本表只包含实际跑完并落盘的局；未完成局不计积分，单独在“未完成”列标出。

---

## 四位组员的分组对照

| 组员 | 参赛 | 总积分 | 场均积分 | 最好名次 |
|---|---|---|---|---|
| zzx | 5 | 195 | 1.03 | 第 3 |
| HK | 5 | 271 | 1.43 | 第 1 |
| 组内分享 | 5 | 193 | 1.02 | 第 9 |
| tablut代码(1) | 5 | 101 | 0.53 | 第 14 |

## 组员之间的小组对抗（只统计跨组对局）

单元格为「本组得分／对局数（胜-和-负）」，行是自己，列是对方。

| 组员 | zzx | HK | 组内分享 | tablut代码(1) | 对外合计 |
|---|---|---|---|---|---|
| zzx | — | 25／50（11-3-36） | 58／50（26-6-18） | 72／50（34-4-12） | 155／150（71-13-66） |
| HK | 75／50（36-3-11） | — | 79／50（39-1-10） | 77／50（37-3-10） | 231／150（112-7-31） |
| 组内分享 | 42／50（18-6-26） | 21／50（10-1-39） | — | 90／50（42-6-2） | 153／150（70-13-67） |
| tablut代码(1) | 28／50（12-4-34） | 23／50（10-3-37） | 10／50（2-6-42） | — | 61／150（24-13-113） |

## 单台机器人指纹（入口文件 + 其本地依赖）

`上报版本`是赛中用于防换代码的目录级指纹，同一目录的多台机器人会相同；本列把范围收窄到入口文件及其真正 import 的本地模块，用来确认每一台的身份。

| 编号 | 组员 | 入口 | 本地文件数 | 单台指纹 |
|---|---|---|---|---|
| Z1 | zzx | `candidates.A` | 2 | `e6c8a150bf3f37b5` |
| Z2 | zzx | `candidates.D` | 4 | `eeb60461535006ac` |
| Z3 | zzx | `candidates.B` | 4 | `8b7e69dad353e7b0` |
| Z4 | zzx | `candidates.C` | 5 | `337b3fd819ca3b67` |
| Z5 | zzx | `candidates.G` | 8 | `ce9f43228530ae70` |
| K1 | HK | `M07_v2` | 1 | `a5948a2ff3435740` |
| K2 | HK | `M10_v2` | 1 | `815d5311660b2f06` |
| K3 | HK | `M04_v2` | 1 | `6ca7f98a6ac4f4b1` |
| K4 | HK | `M08_v2` | 1 | `668cd1907903d1bb` |
| K5 | HK | `M09_v2` | 1 | `69c631238edb3aa9` |
| T1 | 组内分享 | `Team06_v2` | 6 | `372007d7d5c28e51` |
| T2 | 组内分享 | `Team03_v2` | 6 | `8d31e3f6281fec2a` |
| T3 | 组内分享 | `Team10_v2` | 6 | `a0b905fb78eb7cba` |
| T4 | 组内分享 | `Team04_v2` | 6 | `cebbc1ebeef4683b` |
| T5 | 组内分享 | `Team05_v2` | 6 | `020a25acfcd1d2b7` |
| P1 | tablut代码(1) | `Method_04` | 1 | `0d124841a2c04f03` |
| P2 | tablut代码(1) | `Method_01` | 1 | `24091be25afe19cc` |
| P3 | tablut代码(1) | `Method_02` | 1 | `f5e7ed232a322039` |
| P4 | tablut代码(1) | `Method_06` | 1 | `e8dd1ea02a2eeeb3` |
| P5 | tablut代码(1) | `Method_09` | 1 | `f79c7ed8d2e0a98e` |

## 参赛来源

| 编号 | 组员 | 名称 | 模块 | 入选依据 |
|---|---|---|---|---|
| Z1 | zzx | 均衡 α–β | `candidates.A` | round1 30 分，第 1 |
| Z2 | zzx | 选择性深搜 PVS | `candidates.D` | round1 29 分，第 2 |
| Z3 | zzx | 战术增强 α–β | `candidates.B` | round1 26 分，第 3 |
| Z4 | zzx | 空间控制 | `candidates.C` | round1 20 分，第 4 |
| Z5 | zzx | 进化评分 | `candidates.G` | round1 18 分，第 5 |
| K1 | HK | M07_v2 混合两层战术 | `M07_v2` | 复赛并列第 1，14 分 |
| K2 | HK | M10_v2 旗舰混合 | `M10_v2` | 复赛并列第 1，14 分 |
| K3 | HK | M04_v2 渐进拓宽 PW | `M04_v2` | 复赛并列第 3，4 分 |
| K4 | HK | M08_v2 空间威胁估值 | `M08_v2` | 复赛并列第 3，4 分 |
| K5 | HK | M09_v2 树复用与动态控时 | `M09_v2` | 复赛并列第 3，4 分 |
| T1 | 组内分享 | 06-v2 战术延伸 | `Team06_v2` | 初赛累计 84/108，第 1 |
| T2 | 组内分享 | 03-v2 强攻补守 | `Team03_v2` | 复赛累计 44/80，第 1 |
| T3 | 组内分享 | 10-v2 强守补攻 | `Team10_v2` | 复赛累计 33/80，第 5 |
| T4 | 组内分享 | 04-v2 提前查杀 | `Team04_v2` | 复赛累计 41/80，第 3 |
| T5 | 组内分享 | 05-v2 守方保留 PVS | `Team05_v2` | 复赛累计 43/80，第 2 |
| P1 | tablut代码(1) | Method_04 相位分层 | `Method_04` | 初赛 21 分，第 1 |
| P2 | tablut代码(1) | Method_01 强基线 | `Method_01` | 初赛 20 分，并列第 2 |
| P3 | tablut代码(1) | Method_02 威胁空间 | `Method_02` | 初赛 20 分，并列第 2 |
| P4 | tablut代码(1) | Method_06 空着裁剪 + LMR | `Method_06` | 初赛 20 分，并列第 2 |
| P5 | tablut代码(1) | Method_09 不确定性控时 | `Method_09` | 初赛 20 分，并列第 2 |

