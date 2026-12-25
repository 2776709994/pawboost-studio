# PawBoost Studio

**Zero-backend adoption listing coach and budget-capped donation matching widget**, built for the Kaggle competition [PetFinder.my – AI Fur Good](https://www.kaggle.com/competitions/petfinder-ai-fur-good) (targeting the Budget Deployment Award and Main Track).

**Live demo (GitHub Pages):** https://2776709994.github.io/pawboost-studio/
**Demo video (YouTube, 2:07):** https://youtu.be/Xg8-jSzyd78
**Public Kaggle Notebook:** https://www.kaggle.com/code/thesamaelnox/pawboost-studio-zero-backend-adoption-coach

## What it does

1. **Shelter Coach:** Predicts expected AdoptionSpeed tier (0–4) and slow-adoption probability (`P(AdoptionSpeed >= 3)`) from a listing's tabular attributes and hashed story text. Computes model-tested counterfactual levers (photo count, video, fee waiver, story length) by re-running the exported GBDT trees directly in the visitor's browser.
2. **Supporter & Matching Sandbox:** A 1:1 donor-matching widget with strict budget guardrails: a daily pool hard stop (never overspends), a RM 100 per-pet daily match cap, an 8-second cooldown, a 5-gift per-session limit, and a hidden honeypot field for bots. All checkout interactions are simulated sandbox actions ($0 charged).
3. **Cost & Margin Model:** Calculates hosting and inference cost per 1,000 active users using the actual byte sizes of the static build. Because inference runs entirely in JavaScript on the user's device and files are static, inference compute cost is **$0.00 per 1,000 users**.

## Model summary

- Trained on **14,993** official starter listings (`AdoptionSpeed` 0–4). No PetFinder.my pages or endpoints are scraped or requested.
- Features (201 dimensions): scaled age, log fee, fee-free flag, photo/video/quantity features, species/gender/health/care/maturity/fur/color indicators, top-40 breed indicators, and 128 L2-normalized hashed description-token buckets with a fixed integer hash shared bit-for-bit by Python and JavaScript.
- 5-fold cross-validation (out-of-fold):
  - Speed regression MAE: mean baseline **1.0409**, Ridge linear **0.9451**, deployed GBDT (140 trees, max depth 3, learning rate 0.05) **0.9279**.
  - Slow-adoption ROC-AUC: logistic regression **0.6621**, GBDT **0.6901** (chance 0.5000).
- **Documented negative result:** Pawpularity's 12 binary composition tags fail to predict `Pawpularity` better than predicting the mean (CV MAE ~15.44 vs 15.43 dummy; R² ≤ 0). We therefore do not claim or display a photo-appeal score from them.
- The exported trees are stored as JSON and loaded via `model-data.js`, so the site works offline from `file://` as well as on static hosting. Pure-Python and Node/browser JS tree traversal were verified to agree to **< 1e-14** maximum absolute error.

## Real-world money flow (production) vs demo

- **Donor → Shelter / PetFinder nonprofit directly:** production deployment links to the shelter's verified nonprofit payment link (shelter is merchant of record). PawBoost takes **0% commission** and never holds funds.
- **Sponsor → pre-funded match pool with the charity:** matching budgets are pre-funded and capped per day; the widget enforces local budget display and client-side guards, while authoritative balance checks belong at the payment processor's webhook in production.
- **This repository's demo:** 100% sandbox simulation; no real charges occur and no payment credentials are collected. Physical merchandise logistics are excluded entirely.

## Repository layout

- `index.html`, `styles.css`, `features.js`, `app.js`, `model-data.js` — deployable static site (served by GitHub Pages from root). Mirror kept in `web/`.
- `notebook/pawboost_model.ipynb` — self-contained Kaggle notebook reproducing EDA, CV baselines, subgroup error analysis, Pawpularity negative test, and `model.json` export.
- `src/` — Python training/export and build/verification scripts. Put downloaded starter CSVs in `data/` to run locally (raw CSVs are not redistributed under competition rules).
- `assets/` — cover image, UI screenshots, architecture and cost charts.

## Reproduce locally

```bash
python src/train_models.py        # trains models -> writes web/model.json
python src/build_assets.py        # bundles model + breed names + build byte sizes -> web/model-data.js
python src/test_web.py            # Playwright end-to-end tests (desktop + 360px mobile)
```

## License

Code is licensed under **Apache-2.0** (see `LICENSE`). Documentation and figures may be shared under CC BY 4.0. Source starter datasets remain subject to their competition terms.
