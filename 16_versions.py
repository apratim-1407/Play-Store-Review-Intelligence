import pandas as pd

t = pd.read_parquet("data/processed/tagged_all.parquet")
allr = pd.read_parquet("data/processed/clean_all.parquet")

t = t[t["ver"].notna()].copy()
print(f"versioned tagged reviews: {len(t):,}\n")

# infer release date = earliest review carrying that version tag
rel = (t.groupby(["app", "ver"])["at"].min()
        .reset_index().rename(columns={"at": "first_seen"}))
vol = t.groupby(["app", "ver"]).size().reset_index(name="n_neg")
rel = rel.merge(vol, on=["app", "ver"]).sort_values(["app", "first_seen"])

print("=== versions per app (with >=40 negative reviews) ===")
big = rel[rel["n_neg"] >= 40]
print(big.groupby("app").size().to_string())

print("\n=== apna: check inferred dates against date-based version strings ===")
a = rel[rel["app"] == "apna"].tail(12)
print(a[["ver", "first_seen", "n_neg"]].to_string(index=False))

rel.to_csv("data/processed/version_timeline.csv", index=False)
print("\n-> data/processed/version_timeline.csv")