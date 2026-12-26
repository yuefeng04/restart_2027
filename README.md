# restart_2027

2027 考研重启计划 · 学习与代码日志

这个仓库用来记录我从现在起的学习进度：每天一条笔记、一段练习代码，全部用 git 管理。<br>
目的很朴素——四个月后回头看，能看见自己到底做了多少事。

## 我在补什么

| 方向 | 现状 | 目标 |
| --- | --- | --- |
| 机器学习基础 | 做过项目但生疏了 | 复习到能讲清楚每个模型为什么这么选 |
| 大模型应用 | 空白 | 能独立做"调用 + 约束 + 评估"的完整应用 |
| 工程能力 | 没有版本管理 | 会用 git、能写出别人跑得起来的东西 |

## 目录说明

| 文件 | 用途 |
| --- | --- |
| `data.py` | **数据的唯一入口**：读 csv + 切分，全项目只此一份 |
| `models.py` | **模型的唯一入口**：参数表 `MODEL_PARAMS` + `build_model()` + `evaluate()` |
| `baseline.py` | 第 1 步：基线（地板），产出参照数字 |
| `explain.py` | 第 2 步：LightGBM + SHAP 归因 |
| `llm_explain.py` | 第 3 步：大模型把归因写成中文，并做幻觉自检 |
| `main.py` | 日常练习代码 |
| `note.md` | 每日学习笔记 |

## 流水线：四步，两个模型，各管一件事

```
data.py  ──►  baseline.py  ──►  explain.py  ──►  llm_explain.py
 数据切分       HGB（地板）        LGBM + SHAP        大模型写解释
                                ↑
              两个模型共用同一次切分，测试集是同一批 4,253 条
```

**为什么两个脚本用不同的模型，这不算前后不一致：**

| | `baseline.py` | `explain.py` |
| --- | --- | --- |
| 模型 | `HistGradientBoostingRegressor` | `LGBMRegressor` |
| 选它的理由 | **零额外依赖**，别人 clone 下来只装 sklearn 就能复现 | SHAP 的 `TreeExplainer` 对它有原生支持，算归因快 |
| 承担的角色 | **地板**：数据能不能学？后面提升多少？ | **被解释的那个模型实例** |
| 依赖 | 只要 sklearn | 还要 lightgbm、shap |

关键点：**可解释性必须绑定到具体的模型实例**。你不能拿 LGBM 的 SHAP 值去解释 HGB 的预测。
baseline 的产出是"参照系"，explain 的产出才是"要解释的对象"。

### 实测对照（同一批测试集 4,253 条）

| 模型 | R² | RMSE | MAE |
| --- | --- | --- | --- |
| HistGradientBoosting（baseline） | 0.9260 | 9.23 K | 5.54 K |
| LightGBM（explain） | 0.9334 | 8.76 K | 4.84 K |
| 差值 | **+0.0074** | −0.47 K | −0.70 K |

**差 0.007 意味着什么：** 这个任务对"选哪个 GBDT"不敏感，继续换库、调参收益很小。
想真正提分，要去动**特征构造**（比如按化学式分组统计）和对**超导物理**的理解——
这比再调一轮 `num_leaves` 划算得多。

### 一次踩过的隐患（已修）

改之前两个脚本各自写了一遍 `train_test_split`，两次"恰好"切在同一批样本上，
靠的是同文件 + 同列序 + 同 `random_state` 三件事同时成立。
只要有一边多 drop 一列（比如在 baseline 里先做特征筛选），两个 R² 就不可比，**而且不会报错**。

现在切分收在 `data.py` 的 `load_data()` 里，一致性由结构保证，不再靠运气。

## 进度

- [x] 初始化仓库，完成第一次提交
- [x] 配置 `.gitignore`，排除 IDE 配置与数据文件
- [x] 关联 GitHub 远程仓库并推送
- [x] 完成第一个机器学习基线（超导体临界温度预测，R² 0.9260）
- [x] 加上模型可解释性（SHAP，全局 top 特征是 `range_ThermalConductivity`）
- [ ] 接入大模型 API，把归因结果转成自然语言解释
- [ ] 写一个自动检查"解释有没有胡说"的评测脚本

## 常用命令

```bash
python data.py          # 数据体检，不训练（几秒）
python baseline.py      # 基线，产出 metrics_baseline.json
python explain.py       # 归因，产出 explain_output.json（约 1–2 分钟）
python llm_explain.py --mock    # 先用假数据跑通解释流程，不联网
```

```bash
git status              # 看现在有哪些改动
git add .               # 把改动放进暂存区
git commit -m "说明"     # 存档
git push                # 推到 GitHub
git log --oneline       # 看提交历史
```

## 约定

- 代码提交，数据和模型文件不提交（见 `.gitignore`）
- 提交信息写清楚"做了什么"，不写"update"
- 每天至少一次提交

---

*开始于 2026-12-22*
