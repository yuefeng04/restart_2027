"""SuperCon Copilot · 第 2 步：模型归因（SHAP）
输出：每个样本的 top-k 特征贡献，作为下一步"大模型解释"的输入事实。
运行：python explain.py
"""
import json

import numpy as np
import pandas as pd
import shap
from lightgbm import LGBMRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error

FEATURES_FILE = "data/raw/train.csv"

df = pd.read_csv(FEATURES_FILE)
X = df.drop(columns=["critical_temp"])
y = df["critical_temp"]

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

model = LGBMRegressor(
    n_estimators=800,
    learning_rate=0.05,
    num_leaves=127,
    random_state=42,
    n_jobs=-1,
)
model.fit(X_tr, y_tr)

pred = model.predict(X_te)
rmse = np.sqrt(mean_squared_error(y_te, pred))
print("R2: %.4f   RMSE: %.2f K" % (r2_score(y_te, pred), rmse))

# ---- SHAP 归因 ----
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_te)

# 全局：哪些特征整体最重要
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

# 把归因结果落盘，供下一步 llm_explain.py 读取
with open("explain_output.json", "w", encoding="utf-8") as f:
    json.dump(samples, f, ensure_ascii=False, indent=2)
print("\n已保存 explain_output.json，可供 llm_explain.py 使用")
