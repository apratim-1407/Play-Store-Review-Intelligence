import pandas as pd
from classifier import tag

t = pd.read_parquet("data/processed/tagged_all.parquet")
allr = pd.read_parquet("data/processed/clean_all.parquet")

if "severity" not in t.columns:
    print("computing severity...")
    out = [tag(x) for x in t["content"]]
    t["severity"] = [o["severity"] for o in out]
    t["actionable"] = [o["actionable"] for o in out]
    t.to_parquet("data/processed/tagged_all.parquet")

RATINGS = {"workindia": 351_400, "apna": 749_256, "naukri": 2_008_047, "foundit": 86_824}

print("=== fraud-complaint share of all scraped reviews ===")
rows = []
for app in RATINGS:
    n_all = len(allr[allr["app"] == app])
    n_fraud = (t[t["app"] == app]["pred_v2"] == "fake_scam_posting").sum()
    rows.append({"app": app, "scraped": n_all, "fraud": n_fraud,
                 "share_pct": round(n_fraud / n_all * 100, 2)})
print(pd.DataFrame(rows).to_string(index=False))

print("\n=== sizing: WorkIndia ===")
app = "workindia"
r = [x for x in rows if x["app"] == app][0]
share = r["share_pct"] / 100
implied = share * RATINGS[app]

print(f"  {share:.1%} of scraped reviews describe employer fraud")
print(f"  applied to {RATINGS[app]:,} lifetime ratings")
print(f"  -> ~{implied:,.0f} users have publicly reported fraud\n")

print("  ASSUMPTION: users who are defrauded are far more likely to review")
print("  than average. If 5-20% of defrauded users leave a review:\n")
for rate in (0.20, 0.10, 0.05):
    print(f"    {rate:.0%} review rate -> ~{implied/rate:,.0f} affected users")

print("\n  Reviews are negativity-biased, Android-only, and self-selected.")
print("  Treat as order of magnitude, not a count.")

print("\n=== severity-weighted volume (n x mean severity) ===")
sev = t[t["app"].isin(RATINGS)]
sw = sev.groupby(["app", "pred_v2"]).agg(n=("severity", "size"),
                                         mean_sev=("severity", "mean"))
sw["weighted"] = (sw["n"] * sw["mean_sev"]).round(0)
for app in RATINGS:
    print(f"\n{app}")
    print(sw.loc[app].sort_values("weighted", ascending=False).head(4).round(2).to_string())