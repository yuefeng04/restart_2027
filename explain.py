"""explain.py —— 第 2 步：可解释模型 + SHAP 归因

这个脚本产出的是"**一个具体的模型实例**，以及它为什么这么预测"。
后面的 llm_explain.py 只能解释这一个模型，不能拿 baseline 的数字去解释——
归因和模型实例是绑定的，这是可解释性最基本的规矩。

为什么这里换 LightGBM（会被追问，写在最前面）：
    SHAP 的 TreeExplainer 对 LightGBM 有原生支持，算 800 棵树 × 4,253 个样本很快；
    baseline 用的 sklearn HistGradientBoosting 在 SHAP 里支持得晚、也更慢。
    换模型不是为了精度——实测 R² 只从 0.9260 涨到 0.9334（+0.0074，噪声级别），
    是为了"算得动归因"。

为什么两个模型的 R² 可以直接比：
    两个脚本都从 data.py 取数据，切分只有一份定义，测试集必然是同一批 4,253 条。
    （改之前是各切一次，靠 random_state 巧合对齐，埋着隐患。）

运行：python explain.py
产出：屏幕输出 + explain_output.json（供 llm_explain.py 读取）
"""

import json

import numpy as np
import pandas as pd
import shap

from data import load_data
from models import build_model, evaluate

OUTPUT_FILE = "explain_output.json"
BASELINE_FILE = "metrics_baseline.json"


def load_baseline():
    """读 baseline 的数字做对照；没跑过 baseline 就返回 None，不报错"""
    try:
        with open(BASELINE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def main():
    # ---- 1. 同一份数据、同一次切分 ----
    X_tr, X_te, y_tr, y_te = load_data()

    # ---- 2. 训练 ----
    model = build_model("lgbm")
    model.fit(X_tr, y_tr)

    # ---- 3. 评估，并和 baseline 对照 ----
    metrics, pred = evaluate(model, X_te, y_te)
    base = load_baseline()

    print("模型：LGBMRegressor（被解释的那个）")
    if base:
        delta = metrics["r2"] - base["r2"]
        print("R2   : %.4f   （baseline %s 的 %.4f，%+.4f）"
              % (metrics["r2"], base["model"], base["r2"], delta))
        print("RMSE : %.2f K   （baseline %.2f K）" % (metrics["rmse"], base["rmse"]))
        print("MAE  : %.2f K   （baseline %.2f K）" % (metrics["mae"], base["mae"]))
        if abs(delta) < 0.01:
            print("       差值不到 0.01，说明这个任务对模型选择不敏感——")
            print("       想再提分要去动特征和物理理解，继续调 GBDT 收益很小。")
    else:
        print("R2   : %.4f" % metrics["r2"])
        print("RMSE : %.2f K" % metrics["rmse"])
        print("MAE  : %.2f K" % metrics["mae"])
        print("（没找到 %s，先跑 python baseline.py 才能对照）" % BASELINE_FILE)

    # ---- 4. SHAP 归因 ----
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_te)

    # 全局：哪些特征整体最重要（把每个样本的 |SHAP| 取平均）
    global_imp = (
        pd.Series(np.abs(shap_values).mean(axis=0), index=X_te.columns)
        .sort_values(ascending=False)
        .head(10)
    )
    print("\n=== 全局最重要的 10 个特征（平均 |SHAP|，单位 K）===")
    print(global_imp.round(2).to_string())

    def explain_one(row_pos, k=5):
        """取第 row_pos 个测试样本，返回它的 top-k 特征贡献"""
        contrib = pd.Series(shap_values[row_pos], index=X_te.columns)
        # 按绝对值从大到小排，但保留原来的正负号（正=推高，负=拉低）
        top = contrib.reindex(contrib.abs().sort_values(ascending=False).index).head(k)

        return {
            "predicted_Tc": round(float(pred[row_pos]), 2),
            "observed_Tc": round(float(y_te.iloc[row_pos]), 2),
            "top_features": [
                {
                    "feature": name,
                    "shap": round(float(val), 2),
                    "direction": "推高" if val > 0 else "拉低",
                }
                for name, val in top.items()
            ],
        }

    print("\n=== 三个样本的归因（这是要喂给大模型的输入）===")
    samples = [explain_one(pos) for pos in [0, 1, 2]]
    for s in samples:
        print(json.dumps(s, ensure_ascii=False, indent=2))

    # ---- 5. 落盘，供 llm_explain.py 读取 ----
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(samples, f, ensure_ascii=False, indent=2)
    print("\n已保存 %s，可供 llm_explain.py 使用" % OUTPUT_FILE)


if __name__ == "__main__":
    main()
