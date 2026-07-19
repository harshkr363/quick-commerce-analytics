import streamlit as st
import pandas as pd

from database.connection import run_query, using_mock_data
from utils.queries import overview_query
from utils.analytics import apply_filters, period_delta
from utils.mock_data import load_store_locations

from components.sidebar import sidebar
from components.navbar import navbar, welcome_banner
from components.kpi_cards import kpi_card
from components.charts import (
    revenue_engagement_chart,
    delivery_donut,
    sales_performance_chart,
    store_map,
)
from components.activity import recent_activity
from components.products_list import top_products_list

# ==========================================
# Page Configuration
# ==========================================

st.set_page_config(
    page_title="Quick Commerce Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="collapsed",
)

with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ==========================================
# Sidebar Filters
# ==========================================

selected_store, selected_category = sidebar()

# ==========================================
# Load & Filter Data
# ==========================================

raw = run_query(overview_query)
raw["Order_Date"] = pd.to_datetime(raw["Order_Date"])
df = apply_filters(raw, selected_store, selected_category)

# ==========================================
# Navbar + Welcome
# ==========================================

active_tab = navbar()

SUBTITLES = {
    "Dashboard": "Here's your business analytics overview.",
    "Reports": "Search, filter, and export your full order data.",
    "Analytics": "A deeper look at revenue, delivery, and sales trends.",
    "Settings": "Data source, filters, and connection details.",
}

top_col, btn_col = st.columns([4, 1])
with top_col:
    welcome_banner(subtitle=SUBTITLES.get(active_tab, ""), mock=using_mock_data())
with btn_col:
    st.write("")
    st.write("")
    st.download_button(
        "⬇  Generate Report",
        df.to_csv(index=False).encode("utf-8"),
        "quick_commerce_report.csv",
        "text/csv",
        use_container_width=True,
    )


# ==========================================
# DASHBOARD TAB
# ==========================================

def render_kpis():
    revenue_val, revenue_pct = period_delta(df, "Order_Date", "Revenue", "sum")
    profit_val, profit_pct = period_delta(df, "Order_Date", "Profit", "sum")
    orders_val, orders_pct = period_delta(df, "Order_Date", "Order_ID", "count")
    customers_val, customers_pct = period_delta(df, "Order_Date", "Customer_ID", "count")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Total Revenue", f"₹{df['Revenue'].sum():,.0f}", revenue_pct, "#22D3EE")
    with c2:
        kpi_card("Total Profit", f"₹{df['Profit'].sum():,.0f}", profit_pct, "#8B5CF6")
    with c3:
        kpi_card("Total Orders", f"{df['Order_ID'].nunique():,}", orders_pct, "#EC4899")
    with c4:
        kpi_card("Active Customers", f"{df['Customer_ID'].nunique():,}", customers_pct, "#4ADE80")


def render_revenue_and_delivery():
    left, right = st.columns([2, 1])

    with left:
        st.markdown(
            """
<div class="qc-card">
    <div class="qc-card-header">
        <div>
            <div class="qc-card-title">📈 Revenue Analytics</div>
            <div class="qc-card-sub">Daily revenue vs. new customers</div>
        </div>
        <div class="qc-pill">Last 120 days</div>
    </div>
""",
            unsafe_allow_html=True,
        )

        revenue_trend = df.groupby("Order_Date").agg(Revenue=("Revenue", "sum")).reset_index()
        signups_trend = df.groupby("Order_Date").agg(New_Signups=("Customer_ID", "nunique")).reset_index()
        revenue_engagement_chart(revenue_trend, signups_trend)

        today_rev = df[df["Order_Date"] == df["Order_Date"].max()]["Revenue"].sum()
        week_rev = df[df["Order_Date"] > df["Order_Date"].max() - pd.Timedelta(days=7)]["Revenue"].sum()
        last_week_rev = df[
            (df["Order_Date"] <= df["Order_Date"].max() - pd.Timedelta(days=7))
            & (df["Order_Date"] > df["Order_Date"].max() - pd.Timedelta(days=14))
        ]["Revenue"].sum()
        week_delta = week_rev - last_week_rev

        st.markdown(
            f"""
    <div class="qc-stat-strip">
        <div><div class="stat-label">Today</div><div class="stat-value">₹{today_rev:,.0f}</div></div>
        <div><div class="stat-label">This Week</div><div class="stat-value">₹{week_rev:,.0f}</div></div>
        <div><div class="stat-label">vs Last Week</div><div class="stat-value pos">{'+' if week_delta >= 0 else ''}₹{week_delta:,.0f}</div></div>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            """
<div class="qc-card">
    <div class="qc-card-header">
        <div>
            <div class="qc-card-title">🚚 Delivery Performance</div>
            <div class="qc-card-sub">Fulfillment health</div>
        </div>
    </div>
""",
            unsafe_allow_html=True,
        )

        delivery_counts = df["Delivery_Status"].value_counts().reset_index()
        delivery_counts.columns = ["Delivery_Status", "Orders"]
        delivered_pct = round(
            (df["Delivery_Status"] == "Delivered").sum() / max(len(df), 1) * 100, 1
        )

        st.markdown('<div class="qc-donut-wrap">', unsafe_allow_html=True)
        delivery_donut(delivery_counts)
        st.markdown(
            f"""
        <div class="qc-donut-center">
            <div class="big">{delivered_pct}%</div>
            <div class="small">Delivered</div>
        </div>
    </div>
    """,
            unsafe_allow_html=True,
        )

        avg_rating = df["Customer_Rating"].mean()
        on_time_pct = delivered_pct

        st.markdown(
            f"""
    <div class="qc-progress-row"><span>⭐ Avg Rating</span><span>{avg_rating:.1f} / 5.0</span></div>
    <div class="qc-progress-track"><div class="qc-progress-fill" style="width:{avg_rating/5*100:.0f}%; background:#F59E0B;"></div></div>

    <div class="qc-progress-row"><span>🚚 On-Time Delivery</span><span>{on_time_pct:.0f}%</span></div>
    <div class="qc-progress-track"><div class="qc-progress-fill" style="width:{on_time_pct:.0f}%; background:#4ADE80;"></div></div>
""",
            unsafe_allow_html=True,
        )

        top_payment = df["Payment_Method"].value_counts().idxmax() if len(df) else "—"
        st.markdown(
            f"""
    <div class="qc-stat-strip">
        <div><div class="stat-label">Top Payment</div><div class="stat-value" style="font-size:14px;">{top_payment}</div></div>
        <div><div class="stat-label">Repeat Rate</div><div class="stat-value" style="font-size:14px;">{min(95, round(df['Customer_ID'].duplicated().mean()*100))}%</div></div>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )


def render_sales_and_map():
    left2, right2 = st.columns([2, 1])

    with left2:
        st.markdown(
            """
<div class="qc-card">
    <div class="qc-card-header">
        <div>
            <div class="qc-card-title">📊 Sales Performance</div>
            <div class="qc-card-sub">Monthly revenue & profit</div>
        </div>
    </div>
""",
            unsafe_allow_html=True,
        )

        monthly = df.sort_values("Order_Date").copy()
        monthly["Month"] = monthly["Order_Date"].dt.strftime("%b %Y")
        monthly = monthly.groupby("Month", sort=False).agg(
            Revenue=("Revenue", "sum"), Profit=("Profit", "sum")
        ).reset_index()
        sales_performance_chart(monthly)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            """
<div class="qc-card">
    <div class="qc-card-header">
        <div>
            <div class="qc-card-title">🗺️ Store Network</div>
            <div class="qc-card-sub">Revenue by city</div>
        </div>
    </div>
""",
            unsafe_allow_html=True,
        )

        locations = load_store_locations()
        store_rev = df.groupby("Store_Name").agg(Revenue=("Revenue", "sum")).reset_index()
        store_geo = locations.merge(store_rev, on="Store_Name", how="left").fillna(0)
        store_map(store_geo)

        total_rev = max(store_geo["Revenue"].sum(), 1)
        top2 = store_geo.sort_values("Revenue", ascending=False).head(2)
        stat_html = ""
        for _, r in top2.iterrows():
            pct = r["Revenue"] / total_rev * 100
            stat_html += f'<div><div class="stat-label">{r["Store_Name"]}</div><div class="stat-value" style="font-size:15px;">{pct:.0f}% share</div></div>'

        st.markdown(f'<div class="qc-stat-strip">{stat_html}</div></div>', unsafe_allow_html=True)

    with right2:
        st.markdown(
            """
<div class="qc-card">
    <div class="qc-card-header">
        <div class="qc-card-title">🕒 Recent Activity</div>
    </div>
""",
            unsafe_allow_html=True,
        )

        recent = df.sort_values("Order_ID", ascending=False).head(6)
        recent_activity(recent)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            """
<div class="qc-card">
    <div class="qc-card-header">
        <div class="qc-card-title">🏆 Top Selling Products</div>
    </div>
""",
            unsafe_allow_html=True,
        )

        top_products = (
            df.groupby(["Product_Name", "Category"])
            .agg(Revenue=("Revenue", "sum"))
            .reset_index()
            .sort_values("Revenue", ascending=False)
            .head(6)
        )
        top_products_list(top_products)
        st.markdown("</div>", unsafe_allow_html=True)


def render_data_table(expanded=False):
    with st.expander("📋 View & search complete order data", expanded=expanded):
        search = st.text_input(
            "Search", placeholder="Search orders, products, stores…",
            label_visibility="collapsed", key=f"search_{active_tab}",
        )

        table_df = df.sort_values("Order_Date", ascending=False)
        if search:
            mask = table_df.astype(str).apply(lambda x: x.str.contains(search, case=False)).any(axis=1)
            table_df = table_df[mask]

        st.dataframe(table_df, use_container_width=True, height=420)
        st.caption(f"Showing {len(table_df):,} of {len(df):,} filtered orders.")


# ==========================================
# TAB ROUTING
# ==========================================

if active_tab == "Dashboard":
    render_kpis()
    render_revenue_and_delivery()
    render_sales_and_map()
    render_data_table(expanded=False)

elif active_tab == "Analytics":
    render_kpis()
    render_revenue_and_delivery()
    render_sales_and_map()

elif active_tab == "Reports":
    st.markdown(
        """
<div class="qc-card">
    <div class="qc-card-header">
        <div>
            <div class="qc-card-title">📋 Business Report</div>
            <div class="qc-card-sub">Full order-level data for the current filters — search, review, or export.</div>
        </div>
    </div>
""",
        unsafe_allow_html=True,
    )

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Total Revenue", f"₹{df['Revenue'].sum():,.0f}")
    r2.metric("Total Profit", f"₹{df['Profit'].sum():,.0f}")
    r3.metric("Orders", f"{df['Order_ID'].nunique():,}")
    r4.metric("Avg Order Value", f"₹{(df['Revenue'].sum() / max(df['Order_ID'].nunique(),1)):,.0f}")

    st.markdown("</div>", unsafe_allow_html=True)
    render_data_table(expanded=True)

elif active_tab == "Settings":
    st.markdown(
        f"""
<div class="qc-card">
    <div class="qc-card-header">
        <div class="qc-card-title">⚙️ Data Source</div>
    </div>
    <p style="color:#D1D5DB; font-size:14px; line-height:1.7;">
        Status: <b style="color:{'#F59E0B' if using_mock_data() else '#4ADE80'};">
        {'Running on generated sample data' if using_mock_data() else 'Connected to live MySQL database'}
        </b><br>
        To connect a real database, set <code>DB_USER</code>, <code>DB_PASSWORD</code>,
        <code>DB_HOST</code>, <code>DB_PORT</code>, and <code>DB_NAME</code> as environment
        variables before running <code>streamlit run app.py</code>, then restart the app.
    </p>
</div>
<div class="qc-card">
    <div class="qc-card-header">
        <div class="qc-card-title">🎛️ Active Filters</div>
    </div>
    <p style="color:#D1D5DB; font-size:14px;">
        Store: <b>{selected_store}</b> &nbsp;·&nbsp; Category: <b>{selected_category}</b><br>
        Use the sidebar (top-left ☰) to change filters — they apply across every tab.
    </p>
</div>
""",
        unsafe_allow_html=True,
    )

# ==========================================
# Footer
# ==========================================

st.markdown(
    """
<div style="text-align:center; padding:22px 0 6px 0; color:#4B5563; font-size:13px;">
    Built with Streamlit &amp; Plotly · 🛒 Quick Commerce Business Analytics
</div>
""",
    unsafe_allow_html=True,
)
