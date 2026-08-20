import json, time, sys
from pathlib import Path
from google_play_scraper import Sort, reviews
from apps import APPS

RAW = Path("data/raw"); RAW.mkdir(parents=True, exist_ok=True)

BATCH = 200          # reviews per request
MAX_REVIEWS = 50000  # per-app ceiling
LANG, COUNTRY = "en", "in"

def scrape(name, app_id, side, cap=MAX_REVIEWS):
    rows, token, fails = [], None, 0
    while len(rows) < cap:
        try:
            batch, token = reviews(app_id, lang=LANG, country=COUNTRY,
                                   sort=Sort.NEWEST, count=BATCH,
                                   continuation_token=token)
            fails = 0
        except Exception as e:
            fails += 1
            if fails >= 5:
                print(f"\n  giving up after 5 fails: {type(e).__name__}")
                break
            time.sleep(5)
            continue

        if not batch:
            break
        for r in batch:
            r["app"] = name
            r["side"] = side
        rows.extend(batch)
        print(f"\r  {name}: {len(rows):,}", end="", flush=True)
        if token is None:
            break
        time.sleep(0.3)

    out = RAW / f"{name}.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rows, f, default=str, ensure_ascii=False)
    print(f"\r  {name}: {len(rows):,} saved -> {out}")
    return len(rows)

if __name__ == "__main__":
    args = sys.argv[1:]
    cap = MAX_REVIEWS
    targets = APPS

    if args:
        if args[0] == "--test":
            cap = 1000
        else:
            targets = {args[0]: APPS[args[0]]}
            if len(args) > 1:
                cap = int(args[1])

    print(f"scraping {len(targets)} app(s), cap {cap:,} each\n")
    total = 0
    for name, meta in targets.items():
        total += scrape(name, meta["id"], meta["side"], cap)
    print(f"\ndone. {total:,} reviews total.")