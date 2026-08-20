import pandas as pd

RENAME = {"id":"row","company":"app","user_type":"side","rating":"score",
          "date":"at","version":"ver","review":"content"}

def clean(s):
    return (s.fillna("").astype(str).str.replace("\\","",regex=False)
             .str.replace('"',"",regex=False).str.strip().str.lower())

def first_cat(v):
    v = str(v).strip().lower()
    if v.startswith("others"):
        return "__STUCK__"
    return v.split(",")[0].strip()

main = pd.read_csv("data/processed/reading_sample.csv", encoding="utf-8-sig")
main = main.rename(columns={k:v for k,v in RENAME.items() if k in main.columns})
main["primary"] = clean(main["primary"])

resp = pd.read_csv("data/processed/others_resplit.csv", encoding="utf-8-sig")
resp["new_category"] = clean(resp["new_category"])
resp_map = dict(zip(resp["row"], resp["new_category"]))

last = pd.read_csv("data/processed/last_39.csv", encoding="utf-8-sig")
last["final"] = clean(last["final"])
blank = (last["final"] == "").sum()
if blank:
    print(f"!! {blank} of {len(last)} rows in last_39.csv are still blank\n")
last_map = {r: v for r, v in zip(last["row"], last["final"]) if v}

def resolve(row_id, primary):
    if row_id in last_map:
        return last_map[row_id]
    if row_id in resp_map:
        c = first_cat(resp_map[row_id])
        if c != "__STUCK__" and c:
            return c
    c = first_cat(primary)
    return "other" if c == "__STUCK__" or not c else c

main["label"] = [resolve(r, p) for r, p in zip(main["row"], main["primary"])]

print(f"GOLDEN SET: {len(main)} rows\n")
vc = main["label"].value_counts()
for c, n in vc.items():
    print(f"  {c:24} {n:4}  ({n/len(main):5.1%})")

thin = vc[vc < 8]
if len(thin):
    print(f"\n!! thin (<8), can't quote precision: {', '.join(thin.index)}")

print("\n=== seeker vs recruiter ===")
print(pd.crosstab(main["side"], main["label"]).to_string())

main[["row","app","side","score","at","ver","content","label"]].to_csv(
    "data/processed/golden_set.csv", index=False, encoding="utf-8-sig")
print(f"\n-> data/processed/golden_set.csv")