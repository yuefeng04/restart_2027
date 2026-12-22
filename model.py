import pandas as pd, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

df = pd.read_csv("data/raw/train.csv")
X, y = df.drop(columns=["critical_temp"]), df["critical_temp"]

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

model = HistGradientBoostingRegressor(max_iter=500, learning_rate=0.1, random_state=42)
model.fit(X_tr, y_tr)
pred = model.predict(X_te)

print("R2  :", round(r2_score(y_te, pred), 4))
print("RMSE:", round(np.sqrt(mean_squared_error(y_te, pred)), 2), "K")
print("MAE :", round(mean_absolute_error(y_te, pred), 2), "K")
