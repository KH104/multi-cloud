import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

from config.settings import settings

st.set_page_config(page_title="Fraud Detection Dashboard", layout="wide")
st.title("Multi-Cloud Fraud Detection Dashboard")


db_path = Path(settings.sqlite_path)
if not db_path.exists():
    st.warning("Database not found yet. Run the demo first.")
    st.stop()

conn = sqlite3.connect(settings.sqlite_path)
summary_df = pd.read_sql_query(
    """
    SELECT
      (SELECT COUNT(*) FROM transactions) AS total_transactions,
      (SELECT COUNT(*) FROM fraud_alerts) AS total_fraud_alerts
    """,
    conn,
)
alerts_df = pd.read_sql_query(
    """
    SELECT transaction_id, user_id, risk_score, triggered_rules, created_at
    FROM fraud_alerts
    ORDER BY alert_id DESC
    LIMIT 50
    """,
    conn,
)
recent_df = pd.read_sql_query(
    """
    SELECT transaction_id, user_id, amount, risk_score, is_fraud, processed_timestamp
    FROM transactions
    ORDER BY processed_timestamp DESC
    LIMIT 50
    """,
    conn,
)
conn.close()

col1, col2 = st.columns(2)
col1.metric("Total Transactions", int(summary_df.iloc[0]["total_transactions"]))
col2.metric("Fraud Alerts", int(summary_df.iloc[0]["total_fraud_alerts"]))

st.subheader("Latest Fraud Alerts")
st.dataframe(alerts_df, use_container_width=True)

st.subheader("Recent Processed Transactions")
st.dataframe(recent_df, use_container_width=True)
