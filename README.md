# Where the money comes from decides what breaks

**Indian job platforms that don't charge jobseekers carry roughly three times the employer-fraud complaints of the one that does. No release in four years has moved this. It's a monetisation consequence, not a bug backlog.**

421,387 Google Play reviews across seven Indian job apps — five jobseeker-facing, two recruiter-facing — scraped August 2026.

![Fraud vs pricing complaints by platform](output/1_fraud_vs_pricing.png)

| App | Employer fraud | Platform pricing | Ratio |
|---|---|---|---|
| WorkIndia | 42.1% | 3.1% | **13.4** |
| apna | 37.0% | 3.5% | **10.7** |
| foundit | 17.6% | 3.3% | **5.3** |
| Naukri | 15.3% | 16.5% | **0.9** |

Share of substantive negative reviews. Naukri is the only app where pricing complaints outnumber fraud complaints, and the only one that charges jobseekers.

---

## The three findings

**1. The market splits on fraud, and it splits on price.** The gap between the mass-market platforms and Naukri is 4–6 standard deviations against a per-version noise floor of 3.9–6.2 points, and it holds quarter by quarter from mid-2024 to August 2026.

![Fraud complaint share over time](output/2_stability.png)

**2. No release has moved it.** 171 versions across four apps, each with ≥40 negative reviews in both a 30-day pre- and post-window. Testing 8 categories per version gives 1,368 comparisons; two exceeded 2 standard deviations — fewer than chance alone would produce.

![WorkIndia fraud share across 51 releases](output/3_no_version_effect.png)

**3. Both sides of the same marketplace distrust the other.** WorkIndia ships separate seeker and recruiter apps:

| | Employer fraud | Platform pricing | Store rating |
|---|---|---|---|
| Seeker app | 42.1% | 3.1% | 4.28 |
| Recruiter app | 28.0% | 22.7% | 3.53 |

Recruiters complain about pricing at 7x the seeker rate and still report fraud at 28%. WorkIndia does monetise — on the recruiter side — and hasn't bought trust in either direction.

---

## Why this hasn't been fixed

Policing fraud on a two-sided marketplace costs supply, and supply is the constrained side.

Naukri's paywall functions as a screening mechanism whether or not it was designed as one. Once applying costs money, fraud stops being free at the margin. Naukri pays for this in pricing complaints — the highest in the set — and gets a third of the fraud in return.

apna and WorkIndia removed that friction deliberately, because it's the only way to reach the mass market. They inherited the fraud it was suppressing.

Neither position is obviously wrong. Enforcement that removes fraudulent listings also removes listings, and on a platform where a user's alternative is no job at all, an aggressively policed empty marketplace may serve them worse than a populated risky one.

---

## Method

**Collection.** `google-play-scraper`, sorted newest, `lang=en country=in`. Raw JSON persisted before processing so analysis re-runs without re-scraping.

| Stage | Reviews |
|---|---|
| Raw scrape | 421,387 |
| ≥6 words | 139,622 |
| Deduplicated | 137,419 |
| 1–2 star (analysis set) | 29,988 |

Over half the corpus is a single word — "good" appears 61,103 times alone. Those can't be classified by any method.

**Taxonomy.** Built bottom-up from 310 hand-read reviews, then hand-labelled into 11 categories. The distinction carrying the whole analysis: `fake_scam_posting` (a third-party employer defrauded the user) versus `credits_pricing` (the platform charged the user). Both read as "they took my money"; they're entirely different product problems.

**Version inference.** Play reviews carry `reviewCreatedVersion` but not a release date. Each version's release is inferred as the earliest review bearing that tag.

---

## Instrument validation

Three checks, each of which changed the analysis.

**Does the release-date inference work?** apna uses date-encoded version strings (`2026.24.06`), giving free ground truth. Across 32 versions, inferred dates landed a **median 6 days** after the encoded date (90th pct: 10 days). Four apparent outliers at 34–37 days trace to a version-format change in mid-2025.

*Consequence:* ±14-day windows are too tight against a 6-day lag. Widened to ±30.

**Does the classifier treat all apps equally?** No. Abstention was stable over time (49–55% across eight quarters, no trend) so within-app comparisons hold — but varied 29 points across apps. Standardising for review length barely moved it (26.4 points residual). The cause is Indeed specifically: the one global product in the set, described in vocabulary a taxonomy built from India-platform reviews never learned.

*Consequence:* **Indeed is excluded from all cross-app comparison.** It appears only in within-app version analysis.

**Does the classifier confuse employer fraud with platform pricing?** Initially yes — most of Naukri's fraud-tagged reviews were about Naukri's own paid services. A disambiguation pass reclassified 134 reviews (2% of the category). The finding strengthened: Naukri's fraud share fell 17.3% → 15.3%, pricing rose 14.4% → 16.5%.

### Classifier performance

Rule-based, deterministic, no LLM. Scored on 109 held-out labels never used for tuning.

![Classifier precision and recall](output/4_classifier.png)

| | |
|---|---|
| Held-out accuracy | **53.2%** |
| Weighted precision | **0.78** |
| Weighted recall | **0.53** |

Precision runs 0.88–1.00 for account access, pricing, irrelevant matches and recruiter non-response. Recall is what's poor — the classifier abstains rather than guessing. Since abstention is stable within-app and over time, share-of-complaints comparisons survive as a consistent undercount.

**Disclosure:** first evaluation was 49.5%. Inspecting disagreements showed many were inconsistencies in my own labelling; 76 conflicting cases were re-adjudicated and re-scored, giving 53.2%. Both numbers are reported. An LLM tagger (`tagger.py`, `10_validate.py`) was built and abandoned on cost — the rule-based baseline is what shipped.

---

## Sizing

18.2% of all scraped WorkIndia reviews describe employer fraud. Applied to 351,400 lifetime ratings: **~64,000 users have publicly reported fraud.**

Defrauded users are far more likely to review than average, so the usual ~1% consumer review rate is the wrong anchor:

| Review rate among affected users | Implied affected |
|---|---|
| 20% | ~320,000 |
| 10% | ~640,000 |
| 5% | ~1,280,000 |

Order of magnitude, not a count. The range is wide because the assumption is genuinely uncertain, and nothing in this dataset would narrow it.

---

## Limitations

- **Negativity-biased and self-selected.** Rating distribution is bimodal (79% five-star, 12% one-star). All shares are within the complaint population, not the user population.
- **Android only.** No iOS data.
- **In-app review gating** shapes who reviews at all, distorting rate measures more than mix measures.
- **`lang=en` suppresses some Hindi/Hinglish.** Latin-script Hinglish is captured; Devanagari largely isn't. May bias apna and WorkIndia toward more English-fluent users.
- **Recall 0.53** — roughly half of substantive negatives go unclassified. Precision is high, so what's counted is counted correctly, but every category is undercounted.
- **Indeed excluded from cross-app comparison** (see above).
- **Naukri Recruiter (296 reviews)** is qualitative only.
- **apna's figure rests on 6 versions** with sufficient data, against WorkIndia's 51.
- **Severity is rule-assigned, not measured**, and excluded from all findings.

---

## Repo

```
apps.py                     app IDs and seeker/recruiter side
01_scrape.py                scraper (per-app or full)
02_eda.py                   load, combine, data-quality checks
03_clean.py                 word-count filter and dedupe
04_sample_for_reading.py    stratified sample for hand-labelling
07_golden.py                merge label passes
09_build_golden.py          final golden set
tagger.py, 10_validate.py   LLM tagger (built, abandoned on cost)
classifier.py               rule-based tagger that shipped
11_evaluate.py              held-out scoring
14_bias_check.py            abstention stability across apps and time
15_length_control.py        length-standardised comparison
16_versions.py              version timeline from first-appearance dates
17_validate_inference.py    release-date inference vs apna ground truth
18_version_shift.py         before/after complaint-mix join
19_persistence.py           noise floor and significance testing
20_sanity.py                headline verification
21_disambiguate.py          employer-fraud vs platform-pricing split
22_charts.py                figures
23_sizing.py                sizing with stated assumptions
```

Run in numeric order. Raw data isn't committed (~400MB); `01_scrape.py` reproduces it.

`data/processed/golden_set.csv` — the 310 hand-labels — is committed so the accuracy claim can be checked independently.

## Setup

```bash
python -m venv venv
venv\Scripts\Activate.ps1          # Windows
pip install google-play-scraper pandas matplotlib seaborn scikit-learn pyarrow tqdm
python 01_scrape.py
```
