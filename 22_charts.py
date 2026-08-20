import pandas as pd, matplotlib.pyplot as plt
plt.rcParams.update({"figure.dpi": 130, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})

t = pd.read_parquet("data/processed/tagged_all.parquet")
t["at"] = pd.to_datetime(t["at"]).dt.tz_localize(None)
core = t[t["app"].isin(["workindia", "apna", "naukri", "foundit"])]
ORDER = ["workindia", "apna", "foundit", "naukri"]

# --- 1. the headline: fraud vs pricing ---
fig, ax = plt.subplots(figsize=(7, 3.4))
d = pd.DataFrame({
    "fraud": core.groupby("app")["pred_v2"].apply(lambda s: (s=="fake_scam_posting").mean()*100),
    "pricing": core.groupby("app")["pred_v2"].apply(lambda s: (s=="credits_pricing").mean()*100),
}).reindex(ORDER)
d.plot(kind="barh", ax=ax, color=["#c0392b", "#2980b9"], width=.7)
ax.set_xlabel("share of substantive negative reviews (%)")
ax.set_ylabel("")
ax.set_title("Free platforms trade pricing complaints for fraud complaints", loc="left")
ax.legend(["Fraudulent employer", "Platform pricing"], frameon=False)
plt.tight_layout(); plt.savefig("output/1_fraud_vs_pricing.png"); plt.close()

# --- 2. stable over time ---
fig, ax = plt.subplots(figsize=(7, 3.4))
q = core.pivot_table(index=core["at"].dt.to_period("Q").astype(str), columns="app",
                     values="pred_v2", aggfunc=lambda s: (s=="fake_scam_posting").mean()*100)
q = q[q.index >= "2025Q1"]
for app in ORDER:
    if app in q:
        ax.plot(q.index, q[app], marker="o", ms=3, label=app)
ax.set_ylabel("fraud complaint share (%)"); ax.set_ylim(0, 60)
ax.set_title("The gap is structural, not a moment in time", loc="left")
ax.legend(frameon=False); plt.xticks(rotation=45)
plt.tight_layout(); plt.savefig("output/2_stability.png"); plt.close()

# --- 3. no version moves it ---
sh = pd.read_csv("data/processed/version_shifts.csv")
w = sh[sh["app"] == "workindia"].sort_values("date")
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.plot(pd.to_datetime(w["date"]), w["fake_scam_posting__post"]*100, marker="o", ms=3, color="#c0392b")
m = (w["fake_scam_posting__post"]*100).mean()
ax.axhline(m, ls="--", c="gray", lw=1)
ax.text(pd.to_datetime(w["date"]).iloc[1], m+1.5, f"mean {m:.0f}%", color="gray", fontsize=8)
ax.set_ylabel("fraud complaint share (%)"); ax.set_ylim(0, 70)
ax.set_title(f"WorkIndia: {len(w)} releases, no durable change", loc="left")
plt.tight_layout(); plt.savefig("output/3_no_version_effect.png"); plt.close()

# --- 4. classifier validation ---
ev = pd.read_csv("data/processed/eval_heldout.csv", encoding="utf-8-sig")
from sklearn.metrics import precision_recall_fscore_support
cats = sorted(set(ev["label"]) | set(ev["pred"]))
p, r, _, sup = precision_recall_fscore_support(ev["label"], ev["pred"], labels=cats, zero_division=0)
m = pd.DataFrame({"precision": p, "recall": r, "n": sup}, index=cats)
m = m[m["n"] >= 3].sort_values("precision")
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.barh(m.index, m["precision"], color="#27ae60", height=.4, label="precision")
ax.barh([i+0.42 for i in range(len(m))], m["recall"], color="#95a5a6", height=.4, label="recall")
ax.set_xlim(0, 1); ax.legend(frameon=False)
ax.set_title("Classifier: high precision, low recall (conservative)", loc="left")
plt.tight_layout(); plt.savefig("output/4_classifier.png"); plt.close()

print("saved 4 charts to output/")