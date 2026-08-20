import pandas as pd, re

rel = pd.read_csv("data/processed/version_timeline.csv", parse_dates=["first_seen"])
a = rel[rel["app"] == "apna"].copy()

def encoded(v):
    m = re.match(r"^(20\d{2})\.(\d{2})\.(\d{2})$", str(v))
    if not m:
        return None
    y, d, mo = int(m.group(1)), int(m.group(2)), int(m.group(3))
    try:
        return pd.Timestamp(year=y, month=mo, day=d)
    except ValueError:
        return None

a["encoded"] = a["ver"].apply(encoded)
a = a.dropna(subset=["encoded"])
a["lag_days"] = (a["first_seen"].dt.tz_localize(None) - a["encoded"]).dt.days

# only versions plausibly released inside the data window
v = a[(a["n_neg"] >= 5) & (a["lag_days"].between(-5, 60))]

print(f"validated on {len(v)} apna versions\n")
print(f"  median lag: {v['lag_days'].median():.1f} days")
print(f"  mean lag:   {v['lag_days'].mean():.1f} days")
print(f"  90th pct:   {v['lag_days'].quantile(0.9):.1f} days")
print(f"  range:      {v['lag_days'].min()} to {v['lag_days'].max()} days\n")
print(v[["ver", "encoded", "first_seen", "lag_days", "n_neg"]].to_string(index=False))

excluded = len(a) - len(v)
print(f"\nexcluded {excluded} versions (low volume or implausible lag "
      f"-- users on old builds reviewing recently)")