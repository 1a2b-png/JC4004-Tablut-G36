# Tablut 机器人（Method_01 ~ Method_10）

本目录包含十个 Tablut 机器人，编号与小组文档中的十个方案一一对应。每个文件都是一个**独立、自包含**的机器人：规则、评估和搜索全部写在文件内部，只依赖 `numpy` 和 `numba`（均已在 `requirements.txt` 中）。

## 文件与方案对照

| 文件 | 方案 |
|---|---|
| `Method_01.py` | 强基线：迭代加深 α–β + 手工估值 |
| `Method_02.py` | 威胁空间搜索：强化围王威胁 |
| `Method_03.py` | 割点估值：评估王逃生路径的必经点 |
| `Method_04.py` | 相位分层：开局/中局/残局切换权重 |
| `Method_05.py` | 对手建模：记录对手落子偏好并反制 |
| `Method_06.py` | 空着裁剪 + LMR |
| `Method_07.py` | 多主变例根搜索 |
| `Method_08.py` | 残局精确搜索：子力少时加深 |
| `Method_09.py` | 不确定性控时 |
| `Method_10.py` | 综合：合并以上主要机制 |

## 运行环境

- Python 3.12（老师测试环境），依赖见 `requirements.txt`，需含 `numpy` 和 `numba`。
- 每个机器人在 `Player` 构造函数中完成编译预热，**不占用对局的 60 秒时间预算**，符合官方框架要求。

## 用官方框架测试单个机器人

在 `Tablut.py` 末尾把导入的模块名改成要测的方案（不带 `.py`）：

```python
module = __import__("Method_03")
```

然后运行：

```bash
python Tablut.py
```

框架会自动调用 `play_attacker()` / `play_defender()` 并判定胜负、合法性与用时。

## 合规性说明

- 规则（走法、吃子、三种捕王情形、判胜、重复局面）逐项复刻官方 `Tablut.py`，已用 40 局随机对局验证棋盘状态完全一致。
- 所有机器人只通过 `play_attacker()` 和 `play_defender()` 与框架交互，返回 `[[起始行, 起始列], [终点行, 终点列]]`，下标从 0 开始。
- 每个机器人设置了时间管理，60 秒总预算内必定返回一步合法着法。

---

## 仓库内的运行方式

上面这一节是这一族自己的说明（原样保留）。在本仓库里不需要改 `Tablut.py` 的导入，
直接用统一入口指定文件即可：

```bash
python harness/run_match.py --attacker baselines/gll_numba_ab/Method_04.py \
                            --defender ours/Team36.py
```

十个文件逐一是单文件自包含的（约 14.7 KB），只依赖 `numpy` + `numba`，
`class Player` 是唯一入口。加载时它自己的目录会被放到 `sys.path` 前面，
所以同名的 `Method_*.py` 不会互相顶掉。

`check_agents.py` 默认把这十个全部检查一遍。

### 与仓库其余部分的口径差异

- 这一族的 `Player` 不接受 `time_budget` 参数，内部预算写死在文件里；
  用 `--time-budget` 缩短裁判时限只会让它超时判负，不能用来做短时对照。
- 同目录的 `nb_results_preliminary_20261210_203248.{json,md}` 是该族自己跑的 90 局初赛记录，
  与 `results/` 里那三批不是同一批实验，不要混算。
