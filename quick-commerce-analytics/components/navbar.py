import streamlit as st

NAV_ITEMS = ["Dashboard", "Reports", "Analytics", "Settings"]


def navbar():
    """Renders a functional top navbar. Nav items are real st.button widgets
    (styled to look like pill tabs) that switch st.session_state.active_tab.
    Returns the currently active tab name."""

    if "active_tab" not in st.session_state:
        st.session_state.active_tab = "Dashboard"

    st.markdown('<div class="qc-navbar-shell">', unsafe_allow_html=True)
    brand_col, nav_col, icons_col = st.columns([2.6, 4, 1.6], vertical_alignment="center")

    with brand_col:
        st.markdown(
            '<div class="qc-brand"><div class="qc-logo">🛒</div>Quick Commerce Analytics</div>',
            unsafe_allow_html=True,
        )

    with nav_col:
        nav_cols = st.columns(len(NAV_ITEMS))
        for col, item in zip(nav_cols, NAV_ITEMS):
            with col:
                is_active = st.session_state.active_tab == item
                if st.button(
                    item,
                    key=f"nav_{item}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.active_tab = item
                    st.rerun()

    with icons_col:
        i1, i2, i3 = st.columns(3)
        with i1:
            st.button("🔍", key="nav_search", help="Search (coming soon)")
        with i2:
            st.button("🔔", key="nav_bell", help="5 notifications")
        with i3:
            st.button("H", key="nav_avatar", help="Harsh · Admin")

    st.markdown("</div>", unsafe_allow_html=True)

    return st.session_state.active_tab


def welcome_banner(name="Harsh", subtitle="Here's your business analytics overview.", mock=False):
    mock_pill = (
        '<div class="qc-mock-pill">● Running on sample data — connect MySQL for live data</div>'
        if mock else ""
    )

    st.markdown(
        f"""
<div class="qc-welcome">
    <div>
        <h1>Welcome Back, {name}! 👋</h1>
        <p>{subtitle}</p>
        {mock_pill}
    </div>
</div>
""",
        unsafe_allow_html=True,
    )
