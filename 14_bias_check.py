import pandas as pd
from classifier import tag

neg = pd.read_parquet("data/processed/negative_substantive.parquet")
neg["pred"] = [tag(t)["category"] for t in neg["content"]]

print("=== 'other' rate by app (= how often the classifier abstains) ===")
r = neg.groupby("app")["pred"].apply(lambda s: (s == "other").mean()).sort_values()
for app, v in r.items():
    print(f"  {app:16} {v:.1%}")
print(f"\n  spread: {r.max()-r.min():.1%}")

print("\n=== 'other' rate by quarter ===")
q = neg.groupby(neg["at"].dt.to_period("Q"))["pred"].apply(lambda s: (s=='other').mean())
print(q.tail(8).apply(lambda v: f"{v:.1%}").to_string())

print("\n=== 'other' rate by review length ===")
neg["bucket"] = pd.cut(neg["words"], [5,10,20,40,1000],
                       labels=["6-10","11-20","21-40","40+"])
print(neg.groupby("bucket", observed=True)["pred"]
        .apply(lambda s: (s=="other").mean()).apply(lambda v: f"{v:.1%}").to_string())

neg.to_parquet("data/processed/tagged_all.parquet")
print(f"\ntagged {len(neg):,} reviews -> data/processed/tagged_all.parquet")