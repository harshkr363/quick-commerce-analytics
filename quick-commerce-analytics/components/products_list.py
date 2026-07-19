import streamlit as st

CATEGORY_ICON = {
    "Groceries": "🌾",
    "Fruits & Vegetables": "🥦",
    "Dairy & Eggs": "🥛",
    "Snacks & Beverages": "🥤",
    "Personal Care": "🧴",
    "Home Care": "🧽",
    "Electronics": "🔌",
}

COLORS = ["#22D3EE", "#8B5CF6", "#EC4899", "#4ADE80", "#F59E0B", "#60A5FA"]


def top_products_list(df):
    max_rev = max(df["Revenue"].max(), 1) if len(df) else 1

    for i, row in df.iterrows():
        icon = CATEGORY_ICON.get(row["Category"], "📦")
        pct = max(6, round((row["Revenue"] / max_rev) * 100))
        color = COLORS[i % len(COLORS)]

        st.markdown(
            f"""
<div class="qc-product-item">
    <div class="qc-product-icon">{icon}</div>
    <div style="flex:1;">
        <span class="qc-product-name">{row['Product_Name']}</span>
        <span class="qc-product-price">₹{row['Revenue']:,.0f}</span>
        <div class="qc-progress-track" style="margin-top:6px; margin-bottom:0;">
            <div class="qc-progress-fill" style="width:{pct}%; background:{color};"></div>
        </div>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )
