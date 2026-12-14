# FraudShield AI — Transaction Fraud Detection & Explainable Risk Analysis

FraudShield AI is a beginner-friendly fintech + cybersecurity portfolio project. It reviews transactions, assigns a transparent risk score, explains which indicators contributed to that score, and provides a dashboard for batch monitoring.

## Features
- Dashboard with low / medium / high risk distribution.
- Single-transaction risk analysis.
- Batch CSV upload and downloadable risk report.
- Explainable rules: amount, late-night activity, failed attempts, new device, international flag, and country profile.
- Synthetic demo data; no bank connection or paid API key required.

## Tech stack
Python, Streamlit, Plotly, Python standard library.

## Run on Windows (PowerShell)
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open `http://localhost:8501`.

## CSV format
Required columns:
`transaction_id, amount, channel, country, hour, failed_attempts, new_device, international`

Boolean fields accept `true/false`, `1/0`, or `yes/no`.

## Project structure
```text
fraudshield_ai/
├── app.py
├── requirements.txt
├── sample_transactions.csv
├── .env.example
├── .gitignore
└── fraudshield/
    ├── __init__.py
    └── engine.py
```

## Important limitations
This is an educational prototype, not a real bank fraud system. The scoring rules are illustrative and not trained or validated on real transaction data. Do not use it to approve, reject, freeze, or investigate real customer accounts. A production system needs privacy controls, secure data handling, model validation, fairness testing, monitoring, human review, and compliance checks.

## Suggested future upgrades
1. Add a database for transaction history.
2. Add login and role-based analyst access.
3. Add a trained model using a properly licensed, anonymized dataset.
4. Add model metrics: precision, recall, F1, confusion matrix, and false-positive analysis.
5. Add an audit log and analyst case notes.
6. Add an optional LLM explanation layer with citations to internal policy—not as the decision-maker.
