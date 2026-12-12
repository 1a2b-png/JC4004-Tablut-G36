# ARTIFACTS — 表与文件的对应关系

报告里出现的每一个数字，要么能在这里找到产生它的代码，要么在下面被明确标为「不在本仓库」。
标出来的部分不是遗漏，是边界：宁可写清缺什么，也不让读者以为仓库里都有。

## 1. 提交件指纹

| 项目 | 值 |
|---|---|
| 文件 | `ours/Team36.py` |
| 字节数 | 77,971 |
| SHA-256（前 16 位） | `4f5cbb8e7cf51d9f` |
| SHA-256（完整） | `4f5cbb8e7cf51d9f49eb26c3693502656f4cf72a58e16d7d9977b68e5e48c691` |
| 行数 | 2103 |

报告附录引用的正是这个前缀。核验：

```bash
shasum -a 256 ours/Team36.py | cut -c1-16     # → 4f5cbb8e7cf51d9f
```

**它是文件级指纹，改名或格式化都会失效。** 仓库里的这份是原字节拷贝：只把文件名从收到时的
`TeamXX_Champion.py` 改成作业要求的 `Team36.py`，文件内容一个字节未动。

## 2. 四族基线指纹

同样是 SHA-256 前 16 位，可逐行核对。

### 2.1 `baselines/hk_hybrid_mcts` — MCTS–minimax 混合

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `M04_v2.py` | 77,862 | `d708a5c2e9f5a4c7` |
| `M07_v2.py` | 77,810 | `cc83f505f86b9946` |
| `M08_v2.py` | 77,826 | `d35eb32502cdf9ef` |
| `M09_v2.py` | 77,763 | `89995f2b0a6e92ae` |
| `M10_v2.py` | 77,882 | `b58c7fe4addbb7a9` |

### 2.2 `baselines/zzx_alphabeta` — α–β 家族

引擎 `TeamXX.py`（16,789 B，`4cc7c0011f32939e`）加上一个 `Player` 子类 = 一个候选。
`candidates/` 下的十个小文件只是预设参数，真正的搜索在引擎里；`candidates/models/` 是 G/H/I/J
四个学习型预设需要的权重，缺了它们这四个起不来。

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `TeamXX.py` | 16,789 | `4cc7c0011f32939e` |
| `candidates/A.py` | 101 | `fe85c367190f2c2d` |
| `candidates/B.py` | 128 | `4670f03ea3d1d5e6` |
| `candidates/C.py` | 121 | `75899095a3422bc7` |
| `candidates/D.py` | 128 | `73987eec3b11ab78` |
| `candidates/E.py` | 112 | `af4e27bd87214c27` |
| `candidates/F.py` | 117 | `ad7676c1140d1432` |
| `candidates/G.py` | 118 | `60e9ec5fef6a2b35` |
| `candidates/H.py` | 102 | `ca58d4718021062a` |
| `candidates/I.py` | 93 | `c8cd2a4dc9bb861f` |
| `candidates/J.py` | 106 | `8cc09722d277c90f` |

### 2.3 `baselines/gcx_bitboard_pvs` — 位棋盘 PVS

入口是 `TeamNN_v*.py`（约 160–320 B，只做参数绑定），搜索在 `search.py` / `evaluate.py` /
`board.py` / `player.py` / `finalists.py` 五个共享模块里。**这五个文件名不能改**：入口脚本用
`from finalists import ...` 这样的裸名导入。

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `Team03_v2.py` | 320 | `7466514f62aa7de5` |
| `Team04_v2.py` | 320 | `1077a95c4aa166f2` |
| `Team05_v2.py` | 320 | `cd1600b57d3ec202` |
| `Team06_v2.py` | 320 | `2b25256beede9598` |
| `Team10_v2.py` | 320 | `741d7c3fa8442a23` |
| *v1 与其余变体* | | 见目录内 `git log --stat` |

### 2.4 `baselines/gll_numba_ab` — numba 加速 α–β

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `Method_01.py` | 14,766 | `cfa25e7d4d13f96a` |
| `Method_02.py` | 14,750 | `f5deb86a75082f24` |
| `Method_03.py` | 14,751 | `35bac1c0a0b28846` |
| `Method_04.py` | 14,751 | `15467f1d9089604f` |
| `Method_05.py` | 14,750 | `f66e4d24a090bb75` |
| `Method_06.py` | 14,750 | `7e638287d0d0ef9b` |
| `Method_07.py` | 14,751 | `9a6ccecf805baa04` |
| `Method_08.py` | 14,749 | `ef4c688edafffe9a` |
| `Method_09.py` | 14,750 | `13f78bfb3ea20c48` |
| `Method_10.py` | 14,754 | `fbfc67a79b35b552` |

同目录的 `README.md`、`nb_results_preliminary_*.{json,md}` 是该族自己做的 90 局初赛记录，原样保留。

## 3. 报告里的表 ↔ 这里的文件

| 报告位置 | 本仓库能否复现 | 对应文件 |
|---|---|---|
| §2.4 时限对照（12 s 内筛 / 60 s 正式） | 否 | 由写报告同学保存；12 s 是从**内部预算**降到 12 s，与仓库的 60 s 口径不同 |
| §4 复赛 100 局（5 组循环） | 否 | 同上；另有 270 局初赛记录 |
| 图 1（得分率与攻守构成） | 否 | 数据源同 §2.4 |
| 图 2（复赛五组交手矩阵） | 否 | 数据源同 §4 |
| 图 3(a)（M01–M10，90 局） | **部分** | 只有 M04/M07/M08/M09/M10 的 v2 源码；M01–M03、M05、M06 未归档，见第 4 节 |
| 图 3(b)（改进前后的攻守拆分） | 否 | 同 §2.4 |
| 图 4（IPS / 结构散点） | 否 | 来自 80 局 LOO 实验，不在本仓库 |
| 表 A1（最终智能体超参数） | **是** | `ours/Team36.py`：`c_prior 1.55`、`prior_temp 30.0`、`draw 0.38`、`14×10`、`tier 3`、`batch 48`、`57.5 s`、`max_nodes 800000` |
| 表 A2（12 套 × 50 局） | 否 | 由写报告同学保存 |

「否」的六项都来自报告正文的复赛与专项实验，其汇总表与逐局记录在提交材料里另存，
**不能与第 4 节的补充联赛混算** —— 两批的局数、对手集、赛制不同。

## 4. 补充联赛（本仓库独有）

三批，口径一致（官方裁判、每方整局 60 s、两局换边、胜 2 / 和 1 / 负 0）：

| 目录 | 局数 | 覆盖 | 用途 |
|---|---:|---|---|
| `results/arena20/` | 380 | 20 台，两两 2 局 | 判断四族真实水平；表见 `REPORT.md` |
| `results/champion-vs-top5/` | 30 | 提交件 + 前五，两两 2 局 | 提交件在强对手中的位置 |
| `results/combined21/` | 410 | 21 台合并排名（按场均） | 一张表看全部 |

每批都有 `games.csv`（逐局汇总）、`games.jsonl`（逐局棋谱与终局盘面）、`standings.csv`。
`arena20/REPORT.md` 里那张「参赛版本指纹」表是**按族**算的（同族五台显示同一指纹），
不能用来区分同族内部版本；要区分请用第 2 节的逐文件指纹。

## 5. 未归档的东西

- **HK 的 M01–M06。** 只留了 `baselines/hk_hybrid_mcts/比赛记录.txt`，源码没有保存。
  因此图 3(a) 那 90 局的十方案曲线**无法在这里重跑**，只能重跑其中五版。
- **12 s 内部预算档。** 仓库里的 `Player` 把内部预算写死为 57.5 s（提交件）与 58.8 s（HK 五版），
  没有暴露为参数，所以 §2.4 的短时筛选档不能靠改命令行复现。
- **两盘围捕败局的原始棋谱。** 在报告的证据包里，不在本仓库（属实验记录而非代码）。

## 6. 重算指纹

```bash
# 单个
shasum -a 256 ours/Team36.py

# 全仓库入口
find ours baselines -name "*.py" -maxdepth 3 -exec shasum -a 256 {} + | sort -k2
```
