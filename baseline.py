"""SuperCon Copilot · 第一版基线
数据：UCI Superconductivity (id=464)，81 个物理特征 -> critical_temp (K)
运行：在项目根目录执行 python baseline.py
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

RAW = "data/raw/train.csv"

df = pd.read_csv(RAW)
X = df.drop(columns=["critical_temp"])
y = df["critical_temp"]

print("X:", X.shape, " y:", y.shape)
print("目标: 均值 %.2f K, 中位数 %.2f K, 最大 %.2f K"
      % (y.mean(), y.median(), y.max()))

X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = HistGradientBoostingRegressor(
    max_iter=500, learning_rate=0.1, random_state=42
)
model.fit(X_tr, y_tr)
pred = model.predict(X_te)

rmse = np.sqrt(mean_squared_error(y_te, pred))
print("-" * 40)
print("R2   : %.4f" % r2_score(y_te, pred))
print("RMSE : %.2f K" % rmse)
print("MAE  : %.2f K" % mean_absolute_error(y_te, pred))
