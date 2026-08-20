import pandas as pd, numpy as np

t = pd.read_parquet("data/processed/tagged_all.parquet")
allr = pd.read_parquet("data/processed/clean_all.parquet")
rel = pd.read_csv("data/processed/version_timeline.csv", parse_dates=["first_seen"])

for d in (t, allr):
    d["at"] = pd.to_datetime(d["at"]).dt.tz_localize(None)
rel["first_seen"] = rel["first_seen"].dt.tz_localize(None)

W = 30
MIN_N = 40
CATS = ["fake_scam_posting", "irrelevant_matches", "recruiter_no_response",
        "credits_pricing", "app_performance", "account_access",
        "profile_resume_flow", "expired_posting"]

def window(d, app, lo, hi):
    return d[(d["app"] == app) & (d["at"] >= lo) & (d["at"] < hi)]

rows = []
for _, v in rel[rel["n_neg"] >= MIN_N].iterrows():
    app, ver, d0 = v["app"], v["ver"], v["first_seen"]
    lo, hi = d0 - pd.Timedelta(days=W), d0 + pd.Timedelta(days=W)

    pre, post = window(t, app, lo, d0), window(t, app, d0, hi)
    if len(pre) < MIN_N or len(post) < MIN_N:
        continue

    ar_pre, ar_post = window(allr, app, lo, d0), window(allr, app, d0, hi)
    rate_pre = (ar_pre["score"] <= 2).mean() if len(ar_pre) else np.nan
    rate_post = (ar_post["score"] <= 2).mean() if len(ar_post) else np.nan

    r = {"app": app, "ver": ver, "date": d0.date(),
         "n_pre": len(pre), "n_post": len(post),
         "neg_rate_pre": rate_pre, "neg_rate_post": rate_post,
         "neg_rate_delta": rate_post - rate_pre}
    for c in CATS:
        sp, so = (pre["pred"] == c).mean(), (post["pred"] == c).mean()
        r[f"{c}__delta"] = so - sp
        r[f"{c}__post"] = so
    rows.append(r)

df = pd.DataFrame(rows).sort_values(["app", "date"])
df.to_csv("data/processed/version_shifts.csv", index=False)
print(f"{len(df)} versions with enough data on both sides\n")
print(df.groupby("app").size().to_string())

print("\n=== biggest complaint-mix shifts (>=8 pts) ===")
hits = []
for _, r in df.iterrows():
    for c in CATS:
        d = r[f"{c}__delta"]
        if abs(d) >= 0.08:
            hits.append({"app": r["app"], "ver": r["ver"], "date": r["date"],
                         "cat": c, "delta_pts": round(d * 100, 1),
                         "post_share": round(r[f"{c}__post"] * 100, 1),
                         "n_post": r["n_post"]})
h = pd.DataFrame(hits)
if len(h):
    print(h.reindex(h["delta_pts"].abs().sort_values(ascending=False).index)
           .head(25).to_string(index=False))
else:
    print("none -- try lowering the threshold")

print("\n=== biggest negative-RATE jumps ===")
print(df.reindex(df["neg_rate_delta"].abs().sort_values(ascending=False).index)
        [["app", "ver", "date", "neg_rate_pre", "neg_rate_post",
          "neg_rate_delta", "n_post"]].head(10).round(3).to_string(index=False))