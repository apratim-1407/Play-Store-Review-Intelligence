import re, pandas as pd

t = pd.read_parquet("data/processed/tagged_all.parquet")

# does the review accuse the PLATFORM, or a third-party employer?
PLATFORM = re.compile(
    r"paid service|premium|subscri|membership|\bcredits?\b|\bcoins?\b|"
    r"paid version|their (paid|service|plan)|buy.{0,15}(premium|plan|pack)|"
    r"this app.{0,20}(charge|paid|money)|naukri.{0,20}(charge|money|paid)|"
    r"resume (service|writing|booster)|paid app", re.I)

EMPLOYER = re.compile(
    r"(company|companies|consultancy|consultancies|employer|recruiter|hr|agency|agencies)"
    r".{0,40}(money|fraud|fake|scam|cheat|charge|paisa)|"
    r"security (charge|deposit|fee)|registration fee|training fee|"
    r"job.{0,20}(ke liye|for).{0,15}(paise|money)|"
    r"fake (job|posting|vacanc)|jobs are fake|sab fake", re.I)

def refine(row):
    if row["pred"] != "fake_scam_posting":
        return row["pred"]
    txt = str(row["content"])
    p, e = bool(PLATFORM.search(txt)), bool(EMPLOYER.search(txt))
    if p and not e:
        return "credits_pricing"       # accusing the platform's own product
    return "fake_scam_posting"

t["pred_v2"] = t.apply(refine, axis=1)

moved = (t["pred"] != t["pred_v2"]).sum()
print(f"reclassified {moved:,} of {(t['pred']=='fake_scam_posting').sum():,} "
      f"fake_scam reviews as credits_pricing\n")

core = t[t["app"].isin(["apna", "naukri", "workindia", "foundit"])]
print("=== before vs after, share of negatives ===")
for c in ["fake_scam_posting", "credits_pricing"]:
    b = core.groupby("app")["pred"].apply(lambda s: (s == c).mean() * 100)
    a = core.groupby("app")["pred_v2"].apply(lambda s: (s == c).mean() * 100)
    print(f"\n{c}")
    print(pd.DataFrame({"before": b.round(1), "after": a.round(1),
                        "shift": (a - b).round(1)}).to_string())

t.to_parquet("data/processed/tagged_all.parquet")
print("\n=== spot-check 8 that moved ===")
for txt in t[t["pred"] != t["pred_v2"]]["content"].sample(8, random_state=3):
    print(f"  * {str(txt)[:130]}")