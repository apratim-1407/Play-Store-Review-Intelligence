import pandas as pd

df = pd.read_parquet("data/processed/all_reviews.parquet")
print(f"start: {len(df):,}")

# 1. enough text to classify
df = df[df["words"] >= 6]
print(f"after 6+ word filter: {len(df):,}")

# 2. drop repeated long text (real spam, not "good")
before = len(df)
df["norm"] = df["content"].str.lower().str.replace(r"[^a-z0-9 ]", "", regex=True).str.strip()
df = df.drop_duplicates(subset=["app", "norm"], keep="first")
print(f"after dedupe: {len(df):,}  (removed {before - len(df):,})")

# 3. the negative subset -- what gets tagged
neg = df[df["score"] <= 2].copy()
print(f"\nNEGATIVE + substantive: {len(neg):,}")
print(neg.groupby("app").size().to_string())

print("\nversioned share of that:", f"{neg['ver'].notna().mean():.0%}")

print("\n=== monthly volume of taggable negatives ===")
pivot = neg.pivot_table(index=neg["at"].dt.to_period("M"),
                        columns="app", values="score", aggfunc="size")
print(pivot.tail(12).fillna(0).astype(int).to_string())

neg.to_parquet("data/processed/negative_substantive.parquet")
df.to_parquet("data/processed/clean_all.parquet")
print("\nsaved both.")