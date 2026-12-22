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
