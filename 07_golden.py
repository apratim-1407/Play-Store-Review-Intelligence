import pandas as pd

RENAME = {"id": "row", "company": "app", "user_type": "side", "rating": "score",
          "date": "at", "version": "ver", "review": "content"}

def clean(s):
    return (s.fillna("").astype(str).str.replace("\\", "", regex=False)
             .str.replace('"', "", regex=False).str.strip().str.lower())

main = pd.read_csv("data/processed/reading_sample.csv", encoding="utf-8-sig")
main = main.rename(columns={k: v for k, v in RENAME.items() if k in main.columns})

resp = pd.read_csv("data/processed/others_resplit.csv", encoding="utf-8-sig")
resp = resp.rename(columns={k: v for k, v in RENAME.items() if k in resp.columns})
resp["new_category"] = clean(resp["new_category"])

fix = dict(zip(resp["row"], resp["new_category"]))
main["primary"] = clean(main["primary"])
main["label"] = main.apply(
    lambda r: fix.get(r["row"], "") or r["primary"] if r["primary"].startswith("other")
    else r["primary"], axis=1)

main["label"] = main["label"].replace({"": "other"})
main.loc[main["label"].str.startswith("others ("), "label"] = "other"

print(f"golden set: {len(main)} rows\n")
vc = main["label"].value_counts()
for c, n in vc.items():
    print(f"  {c:24} {n:4}  ({n/len(main):5.1%})")

thin = vc[vc < 8]
if len(thin):
    print(f"\n!! under 8 examples -- can't report reliable precision:")
    print("   " + ", ".join(thin.index))

print("\n=== seeker vs recruiter ===")
print(pd.crosstab(main["side"], main["label"]).to_string())

main[["row","app","side","score","at","ver","content","label"]].to_csv(
    "data/processed/golden_set.csv", index=False, encoding="utf-8-sig")
print("\n-> data/processed/golden_set.csv")