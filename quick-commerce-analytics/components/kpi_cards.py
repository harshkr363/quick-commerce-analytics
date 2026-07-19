import streamlit as st


def kpi_card(label, value, delta_pct, accent="#22D3EE"):
    """delta_pct: float, e.g. 8.5 or -4.2"""

    is_up = delta_pct >= 0
    arrow = "▲" if is_up else "▼"
    delta_cls = "up" if is_up else "down"

    st.markdown(
        f"""
<div class="kpi-card" style="--accent:{accent};">
    <div class="kpi-top">
        <div class="kpi-value">{value}</div>
        <div class="kpi-delta {delta_cls}">{arrow} {abs(delta_pct):.1f}%</div>
    </div>
    <div class="kpi-label">{label}</div>
</div>
""",
        unsafe_allow_html=True,
    )
