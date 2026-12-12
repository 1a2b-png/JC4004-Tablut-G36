# zzx_alphabeta — α–β 家族与十个预设

## 结构

```
TeamXX.py            引擎（16,789 B，402 行，单文件自包含）
candidates/
  A.py … J.py        十个预设，每个只有 1–3 行：把某个 Player 子类别名成 Player
  common.py          共享的走子生成与置换表
  search.py          α–β / PVS 主搜索
  mcts.py            两个 MCTS 变体（E、F、J 用到）
  learning.py        学习型预设的推理入口（G、H、I、J）
  feature_schema.py  特征定义
  features_v2.py     V2 特征实现（含旋转/镜像对齐）
  models/            G/H/I/J 的权重（84 KB，缺少则这四个起不来）
  README.md          该族自己的方法学说明与已知限制（原样保留）
```

引擎 `TeamXX.py` 自己是完整可跑的（`class Player` 在 168 行，`time_budget` 默认 58.0 s）；
`candidates/*.py` 只是换个参数或换掉搜索后端。

## 十个预设

| 候选 | 路线 | 入口 |
|---|---|---|
| A | 均衡 α–β（与引擎默认一致） | `from TeamXX import Player` |
| B | 战术增强 | `candidates/B.py` |
| C | 空间控制 | `candidates/C.py` |
| D | 选择性深搜（PVS） | `candidates/D.py` |
| E | MCTS 变体一 | `candidates/E.py` |
| F | MCTS 变体二 | `candidates/F.py` |
| G | 进化参数优化 + α–β | `candidates/G.py` → `learning.EvolvedPlayer` |
| H | 价值网络 | `candidates/H.py` + `models/H_value.npz` |
| I | Q 网络 | `candidates/I.py` + `models/I_q.npz` |
| J | 策略 + 价值双网络 | `candidates/J.py` + `models/J_policy.npz`、`J_value.npz` |

**整包必须一起进仓库。** 十五个模块之间用 `import candidates.*` 的绝对导入互相引用，
并且 G/H/I/J 需要 `candidates/models/` 下的权重文件；只拷 `.py` 会让这四个直接导入失败。

## 跑

入口是带 `candidates` 包的目录，所以 `sys.path` 上要有 `baselines/zzx_alphabeta`：

```bash
python harness/run_match.py --attacker baselines/zzx_alphabeta/TeamXX.py \
                            --defender ours/Team36.py
```

单个预设是 `candidates/` 下的一个模块，不是一个文件路径，所以直接调裁判：

```bash
cd baselines/zzx_alphabeta
python -c "
import sys; sys.path.insert(0, '../..')
from official.Tablut import Tablut
from candidates.G import Player
Tablut().play(Player(), Player())"
```

换成 `from candidates.A import Player` 就是另一个预设。
当时跑 380 局联赛是用 `arena20.py` 按 `candidates.<字母>` 批量导入的，
该驱动脚本未随仓库提供，原因见 `docs/REPRO.md` 第 3 节。

## 已知限制（摘自 `candidates/README.md`）

- 旧「象限」特征存在旋转/镜像不一致，旧局面生成器可能接受重复终局；正式模型没有静默切换特征。
- G/J 后来加入官方初始局面数据与两层搜索蒸馏，替换前的模型有备份；H/I 未变。
- 通过有限的规则测试不代表训练数据无缺陷，也不证明棋力。
