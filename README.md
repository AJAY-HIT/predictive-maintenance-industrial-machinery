# Bearing Lab · Predictive Maintenance for Industrial Machinery

An interactive random forest classifier with a FastAPI backend. The browser shows the model score for one inspection alongside a confusion matrix for unseen machines.

## Quick start

Use Python 3.12 and a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```

Open [Bearing Lab](http://127.0.0.1:8000) or try [POST /api/predict](http://127.0.0.1:8000/docs). Select the high-wear preset and move the threshold. The score stays constant while the classification and evaluation change.

## Experiment design

A seeded generator simulates 48 inspections each for 100 fictional machines. Vibration, temperature, load and hours since service interact with a hidden machine-specific offset. A stochastic function generates binary fault labels. Training uses machines 0–79 and evaluation uses 80–99, preventing the same asset from appearing on both sides of the split.

The dashboard reports precision, recall, ROC AUC, missed faults and false alarms. Precision is undefined if no alerts fire. The feature chart shows global impurity importance. The score is an uncalibrated classifier output, with no specified time-to-failure horizon. This is a classification exercise using synthetic labels, unsuitable for real operations.

Run `python -m unittest -v` to verify input validation, held-out counts and threshold behavior. To use real data, define a fault horizon, group by asset, use a temporal holdout and validate for the target installation.

## Community and license

[How to contribute](CONTRIBUTING.md) · [Report a security concern](SECURITY.md) · [MIT license](LICENSE)
