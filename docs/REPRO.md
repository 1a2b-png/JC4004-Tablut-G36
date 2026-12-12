# REPRO — 从零跑到结果

按顺序做，每一步都写了大概要多久和会得到什么。

## 0. 环境

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # numpy + numba
python -c "import numpy, numba; print(numpy.__version__, numba.__version__)"
```

本文的实验与 `docs/VERIFICATION.md` 的检查都在 Python 3.12.3 / numpy 2.2.6 / numba 0.68.1
（macOS 15.1 arm64）上完成。numba 与 numpy 的大版本要匹配，否则首次编译会报 `AttributeError`。
课程给的 `official/requirements.txt` 是另一套更新的快照（`numpy==2.4.6`、`numba==0.66.0`），
那套未经本次实测，本文所有结论以上面实测的这一组为准。

## 1. 先确认代码能跑（约 10 分钟）

```bash
python harness/check_agents.py
```

逐台加载 21 个入口，各走一攻一守，交给官方裁判判合法。全部 `ok` 再往下走。
第一次跑每个智能体要花 15–30 s 编译 numba 内核，这一步没有捷径。

想单独看一台：

```bash
python harness/check_agents.py ours/Team36.py
```

## 2. 跑一局完整对局（单局 1–4 分钟）

```bash
python harness/run_match.py \
    --attacker ours/Team36.py \
    --defender baselines/hk_hybrid_mcts/M10_v2.py \
    --record /tmp/game.json
```

输出胜方（`A` 攻方 / `D` 守方）、着数、总墙钟时间，`--record` 会把终局盘面一起写进 JSON。

注意事项：

- **每方 60 s 是整局累计**，不是每手。引擎内部留 2.5 s 余量（提交件 57.5 s）。
- **不要用 `--time-budget` 测棋力。** 它只改变裁判的判定线，不改引擎的内部预算；
  把它调到 20 s，HK 与 zzx 两族必然超时判负，得到的结论是假的。它只适合做「接口通不通」的冒烟。
- numba 缓存被重定向到系统临时目录（`NUMBA_CACHE_DIR`），所以仓库目录跑完是干净的。
  删掉 `/tmp/tablut_numba_cache` 会退回首次编译的耗时。

## 3. 复现三批联赛

三批结果已入库（`results/`），要重跑需要联赛驱动脚本。驱动脚本比单局脚本复杂得多
（分片、断点续跑、跨目录 `sys.path` 隔离、每台的逐文件指纹），本次未随仓库提供 ——
它依赖原工作区的目录布局，搬过来会与 `harness/run_match.py` 的加载方式分叉。

所以现在的复现边界是：

| 想做 | 现在能不能 | 怎么做 |
|---|---|---|
| 验证提交件能跑、能走合法着法 | 能 | 第 1、2 节 |
| 验证任意两台之间一局棋 | 能 | 第 2 节，换 `--attacker/--defender` |
| 重跑某两台之间的 2 局换边 | 能 | 第 2 节跑两次，交换参数，`--seed` 不同 |
| 重跑 380 局 / 30 局整批 | 否 | 需要联赛驱动脚本；`results/` 里是当时的原始输出 |
| 重跑报告正文的 100 局复赛 | 否 | 见 `docs/ARTIFACTS.md` 第 3 节 |

`results/*/games.jsonl` 里每一局都记了双方文件名、指纹、种子与终局盘面，
所以「某个数字是怎么来的」可以逐局查到，不依赖重跑。

## 4. 核对报告里的指纹

```bash
shasum -a 256 ours/Team36.py | cut -c1-16
# 4f5cbb8e7cf51d9f   ← 与报告附录一致
```

逐文件指纹表见 `docs/ARTIFACTS.md` 第 2 节。

## 5. 复现报告里的超参数（表 A1）

全部在 `ours/Team36.py`：

| 参数 | 行 | 值 |
|---|---:|---|
| `c_explore`（PUCT 常数） | 2080 | 1.55 |
| `prior_temp`（先验温度） | 2082 | 30.0 |
| `draw_contempt` | 2094 | 0.38 |
| `mm_w1 × mm_w2`（叶端宽度） | 2095–2096 | 14 × 10 |
| `eval_tier`（估值层级） | 2098 | 3 |
| `batch_iters`（批次上限） | 2102 | 48 |
| `time_budget_safe`（内部时限） | 1638 | 57.5 s |
| `max_nodes` | 1598 | 800,000 |

```bash
sed -n '2080,2102p' ours/Team36.py
```

## 6. 一条命令的总检查

```bash
python harness/check_agents.py ours/Team36.py \
  && shasum -a 256 ours/Team36.py | cut -c1-16 \
  && sed -n '1638p;2080p;2095p;2098p' ours/Team36.py
```

三行输出分别回答：能跑吗、是不是那一版、超参数对不对。
