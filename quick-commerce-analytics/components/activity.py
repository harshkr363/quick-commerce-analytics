import streamlit as st
import pandas as pd
from datetime import datetime

STATUS_EMOJI = {"Delivered": "✅", "Delayed": "⏳", "Cancelled": "❌"}


def _time_ago(order_date):
    try:
        d = pd.to_datetime(order_date).date()
    except Exception:
        return ""
    days = (datetime.now().date() - d).days
    if days <= 0:
        return "Today"
    if days == 1:
        return "Yesterday"
    return f"{days} days ago"


def recent_activity(df):
    for _, row in df.iterrows():
        initials = str(row["Customer_ID"])[-2:]
        emoji = STATUS_EMOJI.get(row["Delivery_Status"], "📦")

        st.markdown(
            f"""
<div class="qc-activity-item">
    <div class="qc-activity-avatar">{initials}</div>
    <div style="flex:1;">
        <span class="qc-activity-name">Order #{row['Order_ID']}</span>
        <span class="qc-activity-time">{_time_ago(row['Order_Date'])}</span>
        <div class="qc-activity-desc">{emoji} {row['Product_Name']} · {row['Store_Name']} · ₹{row['Revenue']:,.0f}</div>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )
