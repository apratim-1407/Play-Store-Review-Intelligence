import pandas as pd

t = pd.read_parquet("data/processed/tagged_all.parquet")
t["at"] = pd.to_datetime(t["at"]).dt.tz_localize(None)
core = t[t["app"].isin(["apna", "naukri", "workindia", "foundit"])]

print("=== CHECK 1: is the gap stable over time, or a period effect? ===")
p = core.pivot_table(index=core["at"].dt.to_period("Q"), columns="app",
                     values="pred", aggfunc=lambda s: (s == "fake_scam_posting").mean() * 100)
print(p.tail(10).round(1).to_string())

print("\n=== CHECK 2: does it hold in the common window only? ===")
w = core[(core["at"] >= "2025-02-03") & (core["at"] <= "2026-08-18")]
print((w.groupby("app")["pred"].apply(lambda s: (s == "fake_scam_posting").mean() * 100)
        ).round(1).to_string())
print("\nn per app in window:")
print(w.groupby("app").size().to_string())

print("\n=== CHECK 3: read 6 apna + 6 naukri fake_scam examples ===")
for app in ["apna", "naukri"]:
    print(f"\n--- {app} ---")
    s = core[(core["app"] == app) & (core["pred"] == "fake_scam_posting")]
    for txt in s["content"].sample(6, random_state=1):
        print(f"  * {str(txt)[:150]}")