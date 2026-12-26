*****************************
*2026-12-22*\
git

************************************

# git 命令速查（中文注释版）

## 一、命令怎么拼出来的

`git status` = `git`（程序名） + `status`（子命令），后面的 `-x` 是参数。

| 单词 | 意思 | 用在哪 |
| --- | --- | --- |
| init | initialize，初始化 | `git init` |
| status | 状态 | `git status` |
| add | 添加 | `git add .` |
| commit | 提交 / 存档 | `git commit` |
| push | 推（送到远程） | `git push` |
| pull | 拉（从远程取回） | `git pull` |
| log | 日志 | `git log` |
| clone | 克隆 | `git clone 地址` |
| remote | 远程 | `git remote` |
| restore | 恢复 | `git restore 文件` |
| amend | 修正 | `git commit --amend` |

## 二、那些奇怪的词

| 词 | 英文原意 | git 里指什么 |
| --- | --- | --- |
| origin | 起源 | 远程仓库的默认外号，可改 |
| main | 主线 | 主分支名（以前叫 master） |
| HEAD | 头 | 当前站在哪个提交上 |
| upstream | 上游 | 本地分支对应的远程分支，`-u` 就是设它 |
| stage / cached | 舞台 / 缓存 | 暂存区 |
| tracked / untracked | 被跟踪 / 未跟踪 | git 管不管这个文件 |

## 三、参数

| 参数 | 完整单词 | 意思 |
| --- | --- | --- |
| -m | message | 后面跟提交说明 |
| -u | upstream | 建立本地与远程的追踪关系 |
| -r | recursive | 递归 |
| --oneline | one line | 一个提交只显示一行 |
| --amend | amend | 修改上一次提交 |
| --cached | cached | 只操作暂存区，不动硬盘文件 |
| -sb | short + branch | 简短格式 + 显示分支 |

## 四、报错英文对照

| 英文 | 中文 |
| --- | --- |
| Untracked files | 未跟踪的文件 |
| Changes to be committed | 已暂存、待提交 |
| Changes not staged for commit | 改了但没 add |
| nothing to commit, working tree clean | 没东西可提交 |
| fatal: not a git repository | 当前目录不是 git 仓库 |
| error: remote origin already exists | 已有同名远程，用 set-url 改 |
| Everything up-to-date | 已是最新 |
| Authentication failed | 认证失败，token 有问题 |
| warning: LF will be replaced by CRLF | 换行符警告，可忽略 |

## 五、我踩过的坑

1. git 命令只能在终端敲，不能写在 `.py` 文件里
2. `git add.` 少个空格 → 报 `'add.' is not a git command`
3. remote 地址里的「你的用户名」必须换成真账号名
4. 不要把「示例输出」也粘进终端，只粘以 git 开头的行
5. 提交前先 `git status`，看有没有多余文件被 add
6. `--amend` 会把当前暂存区的所有改动一起吞进这条提交
7. Token 只在终端粘一次，不截图、不发人、不写进代码

## 六、日常三连

```
git add .
git commit -m "改了什么"
git push
```

*****************************
*2026-12-26*
工程习惯：重构 / 模块化 / 单一事实来源

************************************

# restart_2027 重构小结（五题自测复盘）

起因：把散在两个脚本里的数据切分和模型构造，抽成 `data.py` + `models.py`。
重构后指标一字未变：baseline R² 0.9260、LightGBM R² 0.9334、SHAP 三个样本 11.36 / 84.47 / 26.02。

## 一、一句话总纲

**模型可以换，尺子不能换。**

| 什么必须一致（尺子） | 什么可以不同（选择） |
| --- | --- |
| 数据文件 | 用哪个算法 |
| 切分方式（同一批测试样本） | 超参数 |
| 指标定义（R² / RMSE 怎么算） | 树的数量 |
| 预处理流程 | 加不加 SHAP |

模型不同 = 「我做了选择，理由写在 `models.py` 里」；
尺子不同 = 「两个数根本没法比，而且不会报错」。

## 二、五题对照

| # | 题目 | 我的答案 | 精确版（面试可照说） |
| --- | --- | --- | --- |
| ① | 为什么用 `Path(__file__).parent` | 显得水平高、通用 | 相对路径的基准是「当前目录」，那个目录不由我控制；基于脚本位置解析，才能在任何目录下复现 |
| ② | 两个脚本用不同模型，算不算不一致 | 两个个体，baseline 只走一步 | 不算。一致性看数据 / 切分 / 指标口径，不看模型是否同一个 |
| ③ | 为什么把指标写进 json | 通用性大于绝对性 | 可计算的别写死；写死的数字会过期，而且过期了不报错 |
| ④ | 为什么 `import lightgbm` 写在函数里 | 更模块化 | 按需加载（可选依赖）：只跑基线的人不用装 lightgbm / shap |
| ⑤ | 怎么证明重构没改坏 | 更改前后评分不变 | 对，但要扩到「所有对外可见输出」：屏幕、落盘文件、返回值 |

## 三、每题留一条证据

### ① 路径：从别的目录跑一次就知道

```
从 D:\ 运行 data.py（用 __file__）：正常读出 ...\restart_2027\data\raw\train.csv
从 D:\ 用相对路径读 csv      ：FileNotFoundError
```

坑点：PyCharm 默认把工作目录设成项目根，所以**在自己电脑上永远不会暴露**。

### ③ 写死的数字怎么骗人

```
今天：baseline 0.9260，explain 里也写 0.9260        → 看起来一致
把 max_iter 从 500 改成 100 之后：
      baseline 变成 0.9100，explain 里还写着 0.9260 → 互相骗人，且不报错
```

术语：**单一事实来源（single source of truth）**。
判断法：这个数字是我手打的，还是程序算出来的？手打的一律可疑。

### ④ 延迟导入的证据

```
import baseline 用时 2.71 秒
lightgbm 被加载了吗: False
shap 被加载了吗: False
```

写在文件顶部的话，没装 lightgbm 的人连基线都跑不了（ModuleNotFoundError）。

### ⑤ 只核对 R² 不够

| 偷改成 | R² 变吗 | 行为真的没变吗 |
| --- | --- | --- |
| SHAP 的 `axis=0` 写成 `axis=1` | 不变 | ✗ 全局重要性表全错 |
| json 里把数字存成字符串 | 不变（打印一样） | ✗ 下游拿它做减法会崩 |
| 特征列顺序打乱 | 大概率不变 | ✗ 归因和列对不上 |

所以这次不只看 R²，还逐项核了 SHAP 的 11.36 / 84.47 / 26.02。
**R² 检验的是「预测准不准」，检验不了「解释对不对」。**

## 四、以后要养成的两个习惯

1. **先存数字，再动手。** 顺序是「跑一遍存档 → 改代码 → 再跑 → 对比」，
   不是「改完了再想怎么证明没改坏」。
2. **用命令对比，别用眼睛扫。** `fc` 是 Windows 的文件比较命令，没有差异就不打印——静默就是通过。

```powershell
python baseline.py > before.txt     # 改代码之前：先存档
python baseline.py > after.txt      # 改代码之后：再存一份
fc before.txt after.txt             # 逐行比较，没输出 = 完全一致
```

## 五、我踩过的坑（重构相关）

1. 以为「少 drop 一列会让切分错位」——实测索引完全相同。
   `train_test_split` 只对**样本数**做随机排列，跟有几列无关
2. 真正的切分风险在**行**：`dropna`、过滤某类材料、去重、先排序再切
3. 重构验证不能只看 R²，SHAP 数值、落盘字段都要核
4. 两个脚本各写一遍 `train_test_split`，现在「恰好」同批——
   靠的是「同文件 + 同列序 + 同 random_state」三件事同时成立，而且不会报错
