"""models.py —— 模型的唯一入口

为什么要拆出来：

    改之前，两个脚本各写一段模型构造代码，参数散落各处。
    想做"改一个参数看效果"的实验时，你得记住改的是哪个文件里的哪个数，
    更麻烦的是——**两个模型用的不是同一套数据管线时，你分不清提升来自参数还是来自切分**。

    现在参数集中在 MODEL_PARAMS 这张表里，改参数、加模型都只动这一个地方。

两个模型的分工（面试很可能追问，先写清楚）：

    hgb   baseline.py 用
          sklearn 自带的直方图梯度提升树。选它的理由是"零额外依赖"——
          别人 clone 仓库、只装 sklearn 就能复现基线数字，这在作品集里很重要。
          它的定位是**地板**：证明这批数据能学，给出一个参照系。

    lgbm  explain.py 用
          LightGBM。选它的理由不是精度（实测 R² 只比 hgb 高 0.007），
          而是 SHAP 的 TreeExplainer 对它有原生支持，算 800 棵树 × 4,253 个样本的
          归因又快又稳。baseline 那套模型在 SHAP 里支持得晚、也更慢。

    一句话：**一个负责"能复现"，一个负责"能解释"。**
"""

# 模型参数表。想调参就改这里，两个脚本会同时生效
MODEL_PARAMS = {
    "hgb": {
        "max_iter": 500,        # 最多长 500 棵树
        "learning_rate": 0.1,   # 每棵树的学习率
        "random_state": 42,
    },
    "lgbm": {
        "n_estimators": 800,
        "learning_rate": 0.05,  # 树更多、每棵更弱，通常比少而强更稳
        "num_leaves": 127,
        "random_state": 42,
        "n_jobs": -1,           # 用满所有 CPU 核心
        "verbose": -1,          # 关掉 LightGBM 自带的训练日志，输出干净些
    },
}


def build_model(name):
    """
    按名字造一个**没训练过**的模型。返回的对象可以直接 .fit()。

    注意 import 写在函数里面：这样只跑 baseline.py 时，
    根本不会去加载 lightgbm（少一个依赖、少一点启动时间）。
    """
    if name == "hgb":
        from sklearn.ensemble import HistGradientBoostingRegressor

        return HistGradientBoostingRegressor(**MODEL_PARAMS["hgb"])

    if name == "lgbm":
        from lightgbm import LGBMRegressor

        return LGBMRegressor(**MODEL_PARAMS["lgbm"])

    raise ValueError(
        "不认识的模型名：%r，可选：%s" % (name, list(MODEL_PARAMS))
    )


def evaluate(model, X, y):
    """
    算三个回归指标，返回 (指标字典, 预测值数组)。

    放这里而不是让每个脚本自己写，是为了让"怎么算分"只有一份定义。
    两个脚本各写一遍的话，哪天有人把 rmse 写成 mse，对比表就悄悄错了。
    """
    import numpy as np
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    pred = model.predict(X)
    metrics = {
        "r2": round(float(r2_score(y, pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y, pred))), 2),
        "mae": round(float(mean_absolute_error(y, pred)), 2),
    }
    return metrics, pred
