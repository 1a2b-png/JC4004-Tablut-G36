# ours — 提交件

| 项目 | 值 |
|---|---|
| 文件 | `Team36.py` |
| 行数 | 2103 |
| 字节 | 77,971 |
| SHA-256 | `4f5cbb8e7cf51d9f…` |
| 依赖 | `numpy`、`numba`（均属官方 `requirements.txt`） |
| 入口 | `class Player(HybridMCTSPlayer)`，`play_attacker` / `play_defender` |

## 它是什么

一个混合智能体：树搜索用 MCTS（PUCT 选择），叶端不是 rollout 而是两半回合的选择性深搜，
深搜里再嵌一个 α–β 求解器处理强制线。三层的分工是：

| 层 | 干什么 | 关键量 |
|---|---|---|
| 根节点 | 强制线筛查，剪掉「对手下回合就能强制俘王」的着法 | 跳过 2 半回合内的必败着 |
| 叶端 | 14 × 10 的两半回合选择性深搜（宽度 × 深度） | `mm_w1=14`、`mm_w2=10` |
| 叶端之内 | α–β 求解器，只在战术线成立时展开 | 强制俘王 / 强制解围 |
| 估值 | 战略档 `EVAL_STRATEGIC_V2`（`eval_tier=3`） | 通道项：单路 −1.05，V2 档再 −0.35，合计 −1.40 |
| 控时 | 内部预算 57.5 s，余量不足时把批次从 48 降到 16、再降到 8 | `<8 s` 或 `<0.35 s/手` → 16；`<3 s` 或 `<0.15 s/手` → 8 |

代码结构：一个实现类 `HybridMCTSPlayer`（1563 行起，13 个方法）+ 20 个模块级 `@njit` 内核；
`Player`（2072 行）只做预设参数绑定，不含逻辑。

## 它和 `baselines/hk_hybrid_mcts/M10_v2.py` 的关系

同一套引擎，差 58 行（29 行替换）。两类：

1. **20 处 `@njit(cache=True)` → `@njit`。** 提交件不写磁盘缓存 —— 评测目录若只读，
   写缓存会失败。报告 §3.1 若写成「关闭 `cache=True`」是对的；写成「设置 `cache=True`」是反的，
   措辞要按前者。
2. **时间管理。** 内部预算 58.8 → 57.5 s；余量阈值 0.12 → 0.20、0.08 → 0.15；
   并把固定的 48 批次改成 48 → 16 → 8 的动态降档。

所以**不要用 `M10_v2.py` 改名顶替提交件**：参数表和 SHA 都会对不上。

## 超参数（报告表 A1 的来源）

```bash
sed -n '2080,2102p' Team36.py
```

| 参数 | 值 |
|---|---|
| `c_explore` | 1.55 |
| `prior_temp` | 30.0 |
| `draw_contempt` | 0.38 |
| `mm_w1 × mm_w2` | 14 × 10 |
| `eval_tier` | 3（`EVAL_STRATEGIC_V2`） |
| `batch_iters` | 48 |
| `time_budget_safe` | 57.5 s |
| `max_nodes` | 800,000 |

## 单独跑

```bash
# 与官方裁判同目录
mkdir -p /tmp/submit && cp ../official/Tablut.py Team36.py /tmp/submit/
cd /tmp/submit && python -c "
import Team36, Tablut
Tablut.Tablut().play(Team36.Player(), Team36.Player())"
```

或从仓库根用统一入口：

```bash
python harness/run_match.py --attacker ours/Team36.py --defender baselines/hk_hybrid_mcts/M10_v2.py
```

构造 `Player()` 时会调用 `_warmup_jit()`（1709 行）把 numba 内核先编译一遍。
这次预热发生在裁判开始计时之前，所以不计入 60 s；代价是构造本身要花十几秒。
热身做得不彻底时，第一手仍可能触发新的特化编译 —— 这也是内部预算留 2.5 s 余量的原因之一。
