import pandas as pd
from pathlib import Path

# 数据来源：UCI Superconductivity (id=464)，已由 curl 下载至 data/raw/
RAW = Path("data/raw")
df = pd.read_csv(RAW / "train.csv")

X = df.drop(columns=["critical_temp"])   # (21263, 81)
y = df["critical_temp"]                   # (21263,)

print(X.shape, y.shape)
print(y.describe())
