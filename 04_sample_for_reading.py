import pandas as pd

neg = pd.read_parquet("data/processed/negative_substantive.parquet")

# stratified: proportional-ish across apps, weighted to the big three seekers
QUOTA = {"apna": 60, "naukri": 60, "workindia": 70, "indeed": 60,
         "foundit": 25, "workindia_rec": 20, "naukri_rec": 15}

parts = []
for app, n in QUOTA.items():
    sub = neg[neg["app"] == app]
    parts.append(sub.sample(min(n, len(sub)), random_state=42))

sample = pd.concat(parts).sample(frac=1, random_state=42)  # shuffle
sample = sample[["app", "side", "score", "at", "ver", "content"]]
sample.insert(0, "row", range(1, len(sample) + 1))
sample["my_category"] = ""
sample["notes"] = ""

sample.to_csv("data/processed/reading_sample.csv", index=False, encoding="utf-8-sig")
print(f"{len(sample)} reviews -> data/processed/reading_sample.csv")