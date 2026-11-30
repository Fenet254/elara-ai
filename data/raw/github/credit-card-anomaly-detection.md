---
category: projects
status: active
tags:
- github
- Python
- JavaScript
- CSS
title: credit-card-anomaly-detection
url: https://github.com/Fenet254/credit-card-anomaly-detection
---

Repository: credit-card-anomaly-detection
Link: https://github.com/Fenet254/credit-card-anomaly-detection
Description: Credit card anomaly detection using machine learning. Includes data preprocessing, exploratory data analysis (EDA), feature engineering, model training, evaluation, and fraud prediction to identify suspicious transactions accurately and efficiently.
Languages: Python, JavaScript, CSS, HTML
Last pushed: 2026-08-28
---
Credit Card Fraud Detection

Built an unsupervised fraud detection pipeline using Isolation Forest + ECOD + Robust Z-score, rank-averaged and distilled into a supervised HGB model.

No label leakage — Is Fraud? only touches the model during evaluation. No cheating lol.

Live demo:
https://fraud-detection-dashboard-ngzx.onrender.com

Run it:

pip install -r requirements.txt
python main.py --nrows 500000
python main.py

Outputs land in outputs/, including detector_comparison.csv showing the ensemble actually cooks the individual detectors.

Dashboard:

Postgres-backed dashboard with 5 tabs:
Overview · Model Insights · Transactions · Top Flags · Review Queue

The sauce:

features.py → user behavior + transaction features
detectors.py → 3 anomaly detectors
blend.py → ensemble → HGB
evaluate.py → real fraud labels, evaluation only
explain.py → why a transaction got flagged

24M rows?

We fit the heavy detectors on a 2M sample, then score the full dataset. Much faster, still solid.

Basically: find weird transactions → rank them → learn the pattern → flag fraud.