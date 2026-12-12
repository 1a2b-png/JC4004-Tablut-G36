# JC4004-Tablut-G36

JC4004 课程作业（Tablut 智能体竞赛）第 36 组的提交件、内部测试基线与对局工具。

本仓库对应报告 *Report36*（`Report36.pdf`）。报告正文的每一张对局表，都能在这里找到产生它的代码、
跑它的脚本和它的原始输出 —— 见 [docs/ARTIFACTS.md](docs/ARTIFACTS.md)。

---

## 1. 提交件

| 项目 | 值 |
|---|---|
| 文件 | [`ours/Team36.py`](ours/Team36.py) —— 单文件，2103 行 |
| SHA-256 | `4f5cbb8e7cf51d9f49eb26c3693502656f4cf72a58e16d7d9977b68e5e48c691` |
| 依赖 | `numpy`、`numba`（均在官方 `requirements.txt` 内），无本地模块 |
| 入口 | `class Player`，`play_attacker(board)` / `play_defender(board)` |

它与作业提供的 `official/Tablut.py` 放在同一目录下即可直接运行，不需要任何附加文件：

```bash
mkdir -p /tmp/submit && cp official/Tablut.py ours/Team36.py /tmp/submit/
cd /tmp/submit && python -c "
import Team36, Tablut
g = Tablut.Tablut(); g.play(Team36.Player(), Team36.Player())"
```

这一份就是报告里称为 "ours" 的智能体，也是跨族联赛中的 **C1（冠军包）**：
根节点强制线筛查 + 14×10 两半回合选择性深搜 + 内部 α–β 求解器 + 时间降档（48→16→8 批次）。

## 2. 目录

```
official/Tablut.py        作业给的裁判，未改一个字节
ours/Team36.py            提交件
baselines/                四族内部测试基线，各自独立可运行
  hk_hybrid_mcts/           MCTS–minimax 混合（5 版）
  zzx_alphabeta/            α–β 家族 + 10 个预设（含训练权重）
  gcx_bitboard_pvs/         位棋盘 PVS + 38 个变体
  gll_numba_ab/             numba 加速 α–β（10 方案）
harness/                  跑局与检查工具
results/                  三批对局结果（CSV + 逐局 JSONL + 报告）
docs/                     ARTIFACTS（表↔文件映射、指纹）、REPRO（复现步骤）
```

`baselines/` 四个子目录的代码由四位组员分别提供，**文件名与目录内相对位置一律保持原样**：
其中两族通过 `import board`、`from evaluate import evaluate` 这类裸模块名互相引用，
改名会让它们直接跑不起来。加载隔离由 `harness/` 负责 —— 一次只把一个族放进 `sys.path`。

## 3. 安装

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt      # numpy + numba
```

`official/requirements.txt` 是作业方给出的完整环境快照（含与本作业无关的包），
原样保留以备核对；实际只需要上面两个。

## 4. 跑起来

```bash
# 跑一局：提交件执攻，HK 最强基线执守（每方整局 60 s 正式时限）
python harness/run_match.py \
    --attacker ours/Team36.py \
    --defender baselines/hk_hybrid_mcts/M10_v2.py

# 换边再来一局，并把结果写成 JSON
python harness/run_match.py \
    --attacker baselines/hk_hybrid_mcts/M10_v2.py \
    --defender ours/Team36.py --seed 7 --record /tmp/game.json

# 检查全部 22 个入口能否加载并走出合法着法（实测约 4 分钟，numba 首次编译占大头）
python harness/check_agents.py
```

打包时跑过一次全量检查：**22 / 22 通过**，逐台的耗时与首着记在
[docs/VERIFICATION.md](docs/VERIFICATION.md)。这只能说明代码能跑，不说明棋力。

`--time-budget` 只用于连通性冒烟测试。它**不能**让 HK 与 zzx 两族变快：这两族的内部预算
（57.5 s / 58.8 s）写死在类的属性里，缩短裁判时限只会让它们判负。要测棋力就用默认的 60 s。

## 5. 对局结果

三批实验共用同一套口径：官方裁判、双方各 60 s（整局累计）、两局换边、胜 2 / 和 1 / 负 0。
每批的完整方法与逐局记录见各自目录。

| 批次 | 局数 | 内容 | 文件 |
|---|---:|---|---|
| `results/arena20` | 380 | 20 台跨族循环赛（本组 5 + HK 5 + 组内分享 5 + tablut代码(1) 5），每台 19 个对手各 2 局 | [REPORT.md](results/arena20/REPORT.md) |
| `results/champion-vs-top5` | 30 | 提交件与前五名的六强循环，各 2 局 | [REPORT.md](results/champion-vs-top5/REPORT.md) |
| `results/combined21` | 410 | 上两批合并，21 台按场均积分排名 | [SUMMARY.md](results/combined21/SUMMARY.md) |

按场均积分（两批局数不同，故用场均）：

| 排名 | 智能体 | 归属 | 局 | 积分 | 场均 |
|---:|---|---|---:|---:|---:|
| 1 | M10_v2 旗舰混合 | HK | 48 | 84 | 1.75 |
| 2 | M07_v2 混合两层战术 | HK | 48 | 75 | 1.56 |
| 3 | **Team36（本提交件）** | HK / 本组 | 10 | 15 | 1.50 |
| 4 | M04_v2 渐进拓宽 PW | HK | 48 | 57 | 1.19 |

按组员合并的场均积分：HK 1.39、组内分享 1.02、zzx 0.98、tablut代码(1) 0.53。
本组（zzx）的 α–β 家族在执守上并不弱，差距集中在执攻 —— 这也是选型时转向混合方案的实测依据。

> 上述三批是**报告之外的补充实验**，用于在提交前横向核对四族水平。
> 报告正文的复赛 100 局与 12 套对照实验另有记录，其汇总与逐局文件由写报告的同学保存，
> 汇总数字与这里的分开统计，不可混用。

## 6. 已知边界

- **早期变体未归档。** HK 的 M01–M06 只留下了比赛记录，源码没有保留（其中 M04 的 v2 保留在
  `baselines/hk_hybrid_mcts/`）。报告中涉及 M01–M06 的曲线无法从本仓库重跑。
- **两族的内部时限不可调。** 见第 4 节最后一段。
- **`results/` 是补充实验。** 报告正文的 100 局复赛成绩不在这里，见第 5 节末尾的说明。
- 逐局棋谱只保留合并后的 `games.jsonl`；分片文件（`games.shard-*.jsonl`）是同一批数据的中间态，未入库。

## 7. 许可与声明

课程作业提交件，版权归第 36 组四位成员所有；仅供评分与复核，不授权再分发或再使用。
若需引用，见 [LICENSE](LICENSE)。

生成式 AI 的使用范围已在报告 §5 与致谢中说明。
