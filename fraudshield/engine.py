from random import Random

def score_transaction(tx, medium_threshold=40, high_threshold=70):
    score = 0
    reasons = []
    amount = float(tx.get("amount", 0) or 0)
    hour = int(tx.get("hour", 12) or 12)
    failed = int(tx.get("failed_attempts", 0) or 0)
    if amount >= 5000:
        score += 30
        reasons.append("Unusually large transaction amount (USD 5,000 or more).")
    elif amount >= 2000:
        score += 18
        reasons.append("High transaction amount (USD 2,000 or more).")
    if hour <= 5:
        score += 15
        reasons.append("Transaction occurred during late-night hours (00:00–05:00).")
    if failed >= 3:
        score += min(25, 10 + (failed - 3) * 5)
        reasons.append(f"{failed} recent failed attempts were reported.")
    if bool(tx.get("new_device", False)):
        score += 15
        reasons.append("Transaction came from a new or unrecognized device.")
    if bool(tx.get("international", False)):
        score += 12
        reasons.append("Transaction is marked as international.")
    if str(tx.get("country", "")).lower() not in ("india", "unknown", ""):
        score += 8
        reasons.append("Transaction country is outside the demo's usual India profile.")
    score = min(100, score)
    level = "High" if score >= high_threshold else "Medium" if score >= medium_threshold else "Low"
    summary = {
        "High": "Escalate for analyst review before approving or releasing funds.",
        "Medium": "Apply additional verification and review the account context.",
        "Low": "No strong configured indicators were detected; continue normal monitoring."
    }[level]
    return {
        "transaction_id": tx.get("transaction_id", "UNKNOWN"),
        "amount": round(amount, 2),
        "channel": tx.get("channel", "Online"),
        "country": tx.get("country", "Other"),
        "risk_score": score,
        "risk_level": level,
        "reasons": reasons,
        "summary": summary,
    }

def make_demo_transactions():
    rng = Random(23)
    channels = ["Card", "UPI", "Bank Transfer", "Online"]
    countries = ["India", "India", "India", "United States", "Singapore", "United Kingdom"]
    rows = []
    for i in range(1, 61):
        amount = round(rng.choice([120, 450, 900, 1800, 2600, 6200]) * rng.uniform(.6, 1.4), 2)
        rows.append({
            "transaction_id": f"TX-{i:04d}",
            "amount": amount,
            "channel": rng.choice(channels),
            "country": rng.choice(countries),
            "hour": rng.randint(0, 23),
            "failed_attempts": rng.choice([0, 0, 0, 1, 2, 3, 4]),
            "new_device": rng.choice([False, False, False, True]),
            "international": rng.choice([False, False, False, True]),
        })
    return rows

def summarize(rows):
    return {
        "total": len(rows),
        "high": sum(x["risk_level"] == "High" for x in rows),
        "medium": sum(x["risk_level"] == "Medium" for x in rows),
        "low": sum(x["risk_level"] == "Low" for x in rows),
        "amount_total": sum(x["amount"] for x in rows),
    }
