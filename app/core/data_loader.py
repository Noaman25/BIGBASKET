import pandas as pd

df = pd.read_csv("BigBasket Products.csv")

df = df.fillna("")

df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0)
df["sale_price"] = pd.to_numeric(df["sale_price"], errors="coerce").fillna(0)
df["market_price"] = pd.to_numeric(df["market_price"], errors="coerce").fillna(0)