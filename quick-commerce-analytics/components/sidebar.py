import streamlit as st
from database.connection import run_query


def sidebar():
    st.sidebar.markdown("### 🎛️ Filters")

    stores = run_query("SELECT DISTINCT Store_Name FROM analytics_view ORDER BY Store_Name;")
    categories = run_query("SELECT DISTINCT Category FROM analytics_view ORDER BY Category;")

    selected_store = st.sidebar.selectbox("🏪 Store", ["All"] + stores["Store_Name"].tolist())
    selected_category = st.sidebar.selectbox("📦 Category", ["All"] + categories["Category"].tolist())

    st.sidebar.markdown("---")
    st.sidebar.caption("Quick Commerce Business Analytics · v4")

    return selected_store, selected_category
