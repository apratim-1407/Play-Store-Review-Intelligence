import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from classifier import tag

g = pd.read_csv("data/processed/golden_set.csv", encoding="utf-8-sig")
g["label"] = g["label"].str.strip().str.lower()

# stratify only on classes with >=4 examples; everything rarer pooled
counts = g["label"].value_counts()
g["strat"] = g["label"].where(g["label"].map(counts) >= 4, "rare")
if (g["strat"].value_counts() < 2).any():
    strat = None
else:
    strat = g["strat"]

train, test = train_test_split(g, test_size=0.35, random_state=42, stratify=strat)
print(f"tune on {len(train)}, report on {len(test)} held-out"
      f"{'' if strat is not None else ' (unstratified)'}\n")

for name, split in [("TUNING SET", train), ("HELD-OUT SET", test)]:
    pred = [tag(t)["category"] for t in split["content"]]
    print(f"=== {name} — accuracy {accuracy_score(split['label'], pred):.1%} ===")
    if name == "HELD-OUT SET":
        print(classification_report(split["label"], pred, zero_division=0))

test = test.copy()
test["pred"] = [tag(t)["category"] for t in test["content"]]

print("=== confusion (rows=true, cols=predicted) ===")
print(pd.crosstab(test["label"], test["pred"]).to_string())

wrong = test[test["label"] != test["pred"]]
print(f"\n=== {len(wrong)} errors — first 10 ===")
for _, r in wrong.head(10).iterrows():
    print(f"\ntrue={r['label']}  pred={r['pred']}")
    print(f"  {str(r['content'])[:170]}")

test.to_csv("data/processed/eval_heldout.csv", index=False, encoding="utf-8-sig")