import pandas as pd

t = pd.read_parquet("data/processed/tagged_all.parquet")
t["is_other"] = t["pred"] == "other"
t["bucket"] = pd.cut(t["words"], [5,10,20,40,1000], labels=["6-10","11-20","21-40","40+"])

print("=== median review length by app ===")
print(t.groupby("app")["words"].median().sort_values().to_string())

print("\n=== length distribution by app (% of reviews) ===")
mix = pd.crosstab(t["app"], t["bucket"], normalize="index") * 100
print(mix.round(1).to_string())

print("\n=== 'other' rate WITHIN each length bucket ===")
piv = t.pivot_table(index="app", columns="bucket", values="is_other",
                    aggfunc="mean", observed=True) * 100
print(piv.round(1).to_string())

print("\n=== spread within each bucket ===")
for b in piv.columns:
    print(f"  {b:6} {piv[b].max()-piv[b].min():5.1f} pts")

# length-standardised: reweight every app to the same length mix
overall = t["bucket"].value_counts(normalize=True)
adj = (piv.div(100).mul(overall, axis=1).sum(axis=1) * 100).sort_values()
print("\n=== length-standardised 'other' rate ===")
print(adj.round(1).to_string())
print(f"\n  spread after standardising: {adj.max()-adj.min():.1f} pts")