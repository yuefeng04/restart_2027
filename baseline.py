"""baseline.py —— 第 1 步：基线（地板）

先把这个脚本的定位说清楚，因为它容易被误解成"随便写的初版"：

    它产出的**不是最终模型**，而是一个参照系。它只回答两个问题：
        1. 这批数据到底能不能学？——81 个物理特征预测 Tc，R² 能不能过 0.9
        2. 后面换模型、加特征、调参，到底提升了多少？——没有这个数就没法回答

    为什么用 sklearn 自带的 HistGradientBoosting，而不是和 explain.py 一样用 LightGBM：
        因为它零额外依赖。别人 clone 这个仓库、只装 sklearn 就能复现这个数，
        这比"基线高 0.007"重要得多。

    为什么和 explain.py 的模型不同不算"前后不一致"：
        两个模型共用 data.py 的同一次切分，测试集是同一批 4,253 条，
        所以两个 R² 可以直接比。换模型不是为了精度，是为了不同的用途
        （一个求"能复现"，一个求"能解释"），分工写在 models.py 顶部。

运行：python baseline.py
产出：屏幕上的三项指标 + metrics_baseline.json（explain.py 会读它做对照）
"""

import json

from data import TARGET, load_data
from models import build_model, evaluate

METRICS_FILE = "metrics_baseline.json"


def main():
    # ---- 1. 取数据（切分逻辑在 data.py 里，全项目只有一份）----
    X_tr, X_te, y_tr, y_te = load_data()
    print("训练 %d 条 / 测试 %d 条 / 特征 %d 个"
          % (len(X_tr), len(X_te), X_tr.shape[1]))
    print("目标 %s：均值 %.2f K，中位数 %.2f K，最大 %.2f K"
          % (TARGET, y_tr.mean(), y_tr.median(), y_tr.max()))

    # ---- 2. 训练 ----
    model = build_model("hgb")
    model.fit(X_tr, y_tr)

    # ---- 3. 评估（算法定义在 models.evaluate，两个脚本共用）----
    metrics, _ = evaluate(model, X_te, y_te)

    print("-" * 40)
    print("模型：HistGradientBoostingRegressor（baseline / 地板）")
    print("R2   : %.4f" % metrics["r2"])
    print("RMSE : %.2f K" % metrics["rmse"])
    print("MAE  : %.2f K" % metrics["mae"])

    # ---- 4. 落盘，供 explain.py 对照 ----
    record = {
        "model": "HistGradientBoostingRegressor",
        "role": "baseline（地板）",
        "n_train": len(X_tr),
        "n_test": len(X_te),
        **metrics,
    }
    with open(METRICS_FILE, "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)

    print("-" * 40)
    print("已写入 %s，explain.py 会读它来对照。" % METRICS_FILE)
    print("下一步：python explain.py")


if __name__ == "__main__":
    main()
