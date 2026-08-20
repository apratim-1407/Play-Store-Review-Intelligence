import pandas as pd, numpy as np

df = pd.read_csv("data/processed/version_shifts.csv")
CATS = [c.replace("__delta", "") for c in df.columns if c.endswith("__delta")]

print("=== how noisy is each app's complaint mix? ===")
print("(sd of post-release share across versions -- the noise floor)\n")
for app in df["app"].unique():
    a = df[df["app"] == app]
    if len(a) < 5:
        continue
    print(f"{app}  ({len(a)} versions)")
    for c in ["fake_scam_posting", "irrelevant_matches", "credits_pricing"]:
        s = a[f"{c}__post"] * 100
        print(f"   {c:22} mean {s.mean():5.1f}%  sd {s.std():4.1f}  "
              f"n_typical {a['n_post'].median():.0f}")
    print()

print("=== is any shift bigger than 2 standard deviations? ===")
real = []
for app in df["app"].unique():
    a = df[df["app"] == app]
    if len(a) < 8:
        continue
    for c in CATS:
        d = a[f"{c}__delta"] * 100
        sd = d.std()
        for _, r in a.iterrows():
            v = r[f"{c}__delta"] * 100
            if abs(v) > 2 * sd and abs(v) > 8:
                real.append({"app": app, "ver": r["ver"], "date": r["date"],
                             "cat": c, "delta": round(v, 1),
                             "sd_of_deltas": round(sd, 1),
                             "z": round(v / sd, 1), "n_post": r["n_post"]})
r = pd.DataFrame(real)
print(r.to_string(index=False) if len(r) else "  none survive -- as expected")

print("\n=== the level, not the change: mean share by app ===")
lvl = df.groupby("app").apply(
    lambda a: pd.Series({c: (a[f"{c}__post"] * 100).mean() for c in CATS}),
    include_groups=False)
print(lvl.round(1).to_string())