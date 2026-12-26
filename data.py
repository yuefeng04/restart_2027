"""data.py —— 数据的唯一入口

为什么要单独拆一个文件（这是本次改动的全部理由）：

    改之前，baseline.py 和 explain.py 各自 import train_test_split，各切一次。
    两次结果"恰好"一样，靠的是三件事同时成立：
        · 读同一个 csv
        · 列顺序一致（都只 drop 了 critical_temp）
        · 同一个 random_state=42

    这三件事里任何一件变了（比如哪天你在 baseline 里先做了特征筛选），
    两边切出来的"测试集"就不是同一批样本，两个 R² 从此不可比——
    而且**不会报错**，你只会看到两个都挺好看的数字。

    把"读数据 + 切分"收成一个函数，两个脚本都调用它，
    一致性就从"运气"变成了"结构保证"。

另外这里把路径写成了基于 __file__ 的绝对路径：
    Path(__file__).parent 指的是"本文件所在目录"，不是"你当前所在的目录"。
    这样不管你在项目根目录、还是在 D:\ 下面运行，都能找到 data/raw/train.csv。
"""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

# 项目根目录 = 本文件所在目录。以后所有相对路径都从这里拼，就不会错位
ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "raw" / "train.csv"

TARGET = "critical_temp"   # 要预测的那一列（超导临界温度，单位 K）
TEST_SIZE = 0.2            # 20% 做测试集
SEED = 42                  # 随机种子：固定它，每次切出来的才是同一批


def load_data(test_size=TEST_SIZE, seed=SEED):
    """
    读数据 + 切分，返回四个东西：X_tr, X_te, y_tr, y_te

    想让两个脚本都换一批测试集？改这里的 SEED 就行，改一处全生效。
    以前要改两个文件，还容易只改一半。
    """
    df = pd.read_csv(DATA_FILE)
    X = df.drop(columns=[TARGET])   # 81 个物理特征
    y = df[TARGET]

    return train_test_split(X, y, test_size=test_size, random_state=seed)


if __name__ == "__main__":
    # 直接运行本文件 = 只做数据体检，不训练任何模型（几秒就完）
    X_tr, X_te, y_tr, y_te = load_data()

    print("数据文件：", DATA_FILE)
    print("总样本 %d 条，%d 个特征" % (len(X_tr) + len(X_te), X_tr.shape[1]))
    print("训练 %d 条 / 测试 %d 条（test_size=%.1f, seed=%d）"
          % (len(X_tr), len(X_te), TEST_SIZE, SEED))
    print()
    print("目标列 %s 的分布：" % TARGET)
    print("  均值 %.2f K   中位数 %.2f K   最大 %.2f K"
          % (y_tr.mean(), y_tr.median(), y_tr.max()))
    print("  注意：均值远大于中位数，说明分布偏得很厉害——")
    print("  大部分材料 Tc 很低，少数极高。所以 R² 好看不代表每类材料都预测得准。")
