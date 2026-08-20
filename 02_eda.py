import json, glob
import pandas as pd

frames = []
for path in glob.glob("data/raw/*.json"):
    frames.append(pd.DataFrame(json.load(open(path, encoding="utf-8"))))
df = pd.concat(frames, ignore_index=True)

df["at"] = pd.to_datetime(df["at"])
df["month"] = df["at"].dt.to_period("M")
df["ver"] = df["reviewCreatedVersion"]
df["content"] = df["content"].fillna("").astype(str)
df["words"] = df["content"].str.split().str.len()

print(f"TOTAL: {len(df):,} reviews\n")

print("=== per app ===")
summary = df.groupby("app").agg(
    reviews=("score", "size"),
    avg_star=("score", "mean"),
    pct_1_2star=("score", lambda s: (s <= 2).mean() * 100),
    pct_versioned=("ver", lambda s: s.notna().mean() * 100),
    earliest=("at", "min"),
    latest=("at", "max"),
).round(2)
print(summary.to_string(), "\n")

print("=== how much text? (the taggability problem) ===")
print(f"empty:        {(df['words'] == 0).mean():.1%}")
print(f"1-3 words:    {df['words'].between(1, 3).mean():.1%}")
print(f"4-9 words:    {df['words'].between(4, 9).mean():.1%}")
print(f"10+ words:    {(df['words'] >= 10).mean():.1%}")

neg = df[df["score"] <= 2]
print(f"\nnegative reviews (1-2 star): {len(neg):,}")
print(f"  of those, 10+ words: {(neg['words'] >= 10).sum():,}"
      f" ({(neg['words'] >= 10).mean():.1%})")

print("\n=== duplicate text (bot/spam signal) ===")
dupes = df["content"].str.lower().str.strip().duplicated().sum()
print(f"repeated review text: {dupes:,} ({dupes/len(df):.1%})")
print("\nmost repeated:")
print(df["content"].str.lower().str.strip().value_counts().head(5).to_string())

df.to_parquet("data/processed/all_reviews.parquet")
print(f"\nsaved -> data/processed/all_reviews.parquet")