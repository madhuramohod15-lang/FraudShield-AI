import streamlit as st
import plotly.express as px
from fraudshield.engine import score_transaction, make_demo_transactions, summarize

st.set_page_config(page_title="FraudShield AI", page_icon="🛡️", layout="wide")

st.title("🛡️ FraudShield AI")
st.subheader("Transaction Fraud Detection & Explainable Risk Analysis")
st.caption("Educational fintech prototype using transparent risk rules and synthetic transaction data. Not a production fraud-control system.")

with st.sidebar:
    st.header("Risk settings")
    high_threshold = st.slider("High-risk threshold", 20, 100, 70)
    medium_threshold = st.slider("Medium-risk threshold", 10, 90, 40)
    st.divider()
    st.caption("Demo data is synthetic. No real bank account or payment data is used.")

tab1, tab2, tab3 = st.tabs(["📊 Risk dashboard", "🔎 Check a transaction", "🧪 Batch analysis"])

if "transactions" not in st.session_state:
    st.session_state.transactions = make_demo_transactions()

with tab1:
    st.markdown("### Transaction monitoring overview")
    rows = st.session_state.transactions
    scored = [score_transaction(x, medium_threshold, high_threshold) for x in rows]
    metrics = summarize(scored)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transactions reviewed", metrics["total"])
    c2.metric("High-risk alerts", metrics["high"])
    c3.metric("Medium-risk alerts", metrics["medium"])
    c4.metric("Total transaction value", f"${metrics['amount_total']:,.2f}")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Risk distribution")
        counts = {"Low": metrics["low"], "Medium": metrics["medium"], "High": metrics["high"]}
        fig = px.pie(names=list(counts.keys()), values=list(counts.values()), hole=0.55)
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown("#### Risk by transaction channel")
        by_channel = {}
        for item in scored:
            by_channel.setdefault(item["channel"], {"Low": 0, "Medium": 0, "High": 0})
            by_channel[item["channel"]][item["risk_level"]] += 1
        chart_rows = [{"Channel": ch, "Risk": level, "Count": count}
                      for ch, vals in by_channel.items() for level, count in vals.items()]
        fig = px.bar(chart_rows, x="Channel", y="Count", color="Risk", barmode="stack")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Latest reviewed transactions")
    display = [{k: x[k] for k in ("transaction_id", "amount", "channel", "country", "risk_score", "risk_level")} for x in scored]
    st.dataframe(display, use_container_width=True, hide_index=True)

with tab2:
    st.markdown("### Run a transaction risk check")
    with st.form("transaction_form"):
        col1, col2 = st.columns(2)
        with col1:
            tx_id = st.text_input("Transaction ID", "TX-NEW-001")
            amount = st.number_input("Transaction amount (USD)", min_value=0.01, value=1250.0, step=50.0)
            channel = st.selectbox("Channel", ["Card", "UPI", "Bank Transfer", "Online"])
            country = st.selectbox("Transaction country", ["India", "United States", "United Kingdom", "Singapore", "Other"])
        with col2:
            hour = st.slider("Hour of transaction (24-hour)", 0, 23, 2)
            failed = st.number_input("Recent failed attempts", min_value=0, max_value=20, value=3)
            new_device = st.checkbox("New or unrecognized device")
            international = st.checkbox("International transaction")
        submitted = st.form_submit_button("Analyze transaction", type="primary")
    if submitted:
        tx = {"transaction_id": tx_id, "amount": amount, "channel": channel, "country": country,
              "hour": hour, "failed_attempts": failed, "new_device": new_device,
              "international": international}
        result = score_transaction(tx, medium_threshold, high_threshold)
        st.markdown(f"## Risk: {result['risk_level']} — {result['risk_score']}/100")
        st.progress(result["risk_score"])
        st.write(result["summary"])
        st.markdown("#### Why was this score assigned?")
        if result["reasons"]:
            for reason in result["reasons"]:
                st.write("• " + reason)
        else:
            st.success("No configured risk indicators were triggered.")
        st.info("A risk score is a review aid, not proof of fraud. A human analyst should investigate before taking action.")

with tab3:
    st.markdown("### Analyze a batch of transactions")
    st.write("Upload a CSV with columns: transaction_id, amount, channel, country, hour, failed_attempts, new_device, international.")
    uploaded = st.file_uploader("Upload transaction CSV", type=["csv"])
    if uploaded:
        import csv
        import io
        try:
            raw = list(csv.DictReader(io.StringIO(uploaded.getvalue().decode("utf-8-sig"))))
            parsed = []
            for r in raw:
                parsed.append({
                    "transaction_id": r.get("transaction_id", "UNKNOWN"),
                    "amount": float(r.get("amount", 0) or 0),
                    "channel": r.get("channel", "Online"),
                    "country": r.get("country", "Other"),
                    "hour": int(float(r.get("hour", 12) or 12)),
                    "failed_attempts": int(float(r.get("failed_attempts", 0) or 0)),
                    "new_device": str(r.get("new_device", "false")).lower() in ("true", "1", "yes"),
                    "international": str(r.get("international", "false")).lower() in ("true", "1", "yes"),
                })
            results = [score_transaction(x, medium_threshold, high_threshold) for x in parsed]
            st.success(f"Analyzed {len(results)} transactions.")
            st.dataframe(results, use_container_width=True, hide_index=True)
            csv_data = __import__("io").StringIO()
            writer = __import__("csv").DictWriter(csv_data, fieldnames=list(results[0].keys()) if results else [])
            if results:
                writer.writeheader()
                writer.writerows(results)
                st.download_button("Download risk report", csv_data.getvalue(), "fraudshield_risk_report.csv", "text/csv")
        except Exception as exc:
            st.error(f"Could not read this CSV: {exc}")
    else:
        st.download_button("Download sample CSV", open("sample_transactions.csv", "rb"),
                           "sample_transactions.csv", "text/csv")
