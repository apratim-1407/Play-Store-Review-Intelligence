import pandas as pd, time
from tagger import tag_batch

g = pd.read_csv("data/processed/golden_set.csv", encoding="utf-8-sig")
items = [{"id": int(r["row"]), "text": str(r["content"])} for _, r in g.iterrows()]

preds, in_tok, out_tok = [], 0, 0
B = 15
for i in range(0, len(items), B):
    batch = items[i:i+B]
    try:
        out, usage = tag_batch(batch)
        preds.extend(out)
        in_tok += usage.input_tokens; out_tok += usage.output_tokens
    except Exception as e:
        print(f"  batch {i} failed: {type(e).__name__}: {e}")
    print(f"\r  {min(i+B, len(items))}/{len(items)}", end="", flush=True)
    time.sleep(0.5)

p = pd.DataFrame(preds).rename(columns={"id": "row", "category": "pred"})
p.to_csv("data/processed/golden_predictions.csv", index=False)

cost = in_tok/1e6*3 + out_tok/1e6*15
print(f"\n\ntokens: {in_tok:,} in / {out_tok:,} out  (~${cost:.2f})")
print(f"est. for 30k reviews: ${cost * 30000/len(items):.2f}")
print(f"tagged {len(p)} of {len(items)}")