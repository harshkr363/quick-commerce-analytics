import streamlit as st
import plotly.graph_objects as go
import pandas as pd

PURPLE = "#8B5CF6"
CYAN = "#22D3EE"
PINK = "#EC4899"
GREEN = "#4ADE80"
AMBER = "#F59E0B"

BASE_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#9CA3AF", family="Inter, sans-serif", size=12),
    margin=dict(l=10, r=10, t=10, b=10),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
        font=dict(color="#D1D5DB", size=12),
    ),
    hoverlabel=dict(bgcolor="#111827", font_color="#fff", bordercolor=CYAN),
)

GRID = dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", zeroline=False)
NO_GRID = dict(showgrid=False, zeroline=False)


def _glow_line(fig, x, y, color, name):
    # soft glow: several translucent thick lines beneath the main line
    for width, opacity in [(14, 0.05), (9, 0.08), (5, 0.12)]:
        fig.add_trace(go.Scatter(
            x=x, y=y, mode="lines", line=dict(color=color, width=width),
            opacity=opacity, hoverinfo="skip", showlegend=False,
        ))
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="lines+markers", name=name,
        line=dict(color=color, width=2.5, shape="spline"),
        marker=dict(size=5, color=color, line=dict(width=1, color="#0b0f1a")),
    ))


def revenue_engagement_chart(revenue_df, signups_df, height=300):
    fig = go.Figure()
    _glow_line(fig, revenue_df["Order_Date"], revenue_df["Revenue"], PURPLE, "Revenue (₹)")
    _glow_line(fig, signups_df["Order_Date"], signups_df["New_Signups"] * (revenue_df["Revenue"].max() / max(signups_df["New_Signups"].max(), 1)), CYAN, "New Customers (scaled)")

    fig.update_layout(**BASE_LAYOUT, height=height, xaxis=NO_GRID, yaxis=GRID)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def delivery_donut(df, height=230):
    colors = {"Delivered": GREEN, "Delayed": AMBER, "Cancelled": PINK}
    seq = [colors.get(v, CYAN) for v in df["Delivery_Status"]]

    fig = go.Figure(data=[go.Pie(
        labels=df["Delivery_Status"], values=df["Orders"],
        hole=0.68, marker=dict(colors=seq, line=dict(color="#05070d", width=3)),
        textinfo="none", sort=False,
    )])
    fig.update_layout(**BASE_LAYOUT, height=height, showlegend=False)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def sales_performance_chart(monthly_df, height=300):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=monthly_df["Month"], y=monthly_df["Profit"], name="Profit",
        marker=dict(color=CYAN, opacity=0.55, line=dict(width=0)),
    ))
    _glow_line(fig, monthly_df["Month"], monthly_df["Revenue"], PURPLE, "Revenue")

    fig.update_layout(**BASE_LAYOUT, height=height, xaxis=NO_GRID, yaxis=GRID, barmode="overlay")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def store_map(store_df, height=300):
    max_rev = max(store_df["Revenue"].max(), 1)
    sizes = 14 + (store_df["Revenue"] / max_rev) * 26

    fig = go.Figure()

    # glow halo
    fig.add_trace(go.Scattergeo(
        lon=store_df["Longitude"], lat=store_df["Latitude"],
        mode="markers",
        marker=dict(size=sizes * 2.1, color=CYAN, opacity=0.12, line=dict(width=0)),
        hoverinfo="skip", showlegend=False,
    ))
    fig.add_trace(go.Scattergeo(
        lon=store_df["Longitude"], lat=store_df["Latitude"],
        mode="markers",
        marker=dict(
            size=sizes, color=store_df["Revenue"], colorscale=[[0, PURPLE], [1, CYAN]],
            line=dict(width=1.5, color="#0b0f1a"), opacity=0.95,
        ),
        text=store_df["Store_Name"] + "<br>₹" + store_df["Revenue"].round(0).astype(int).astype(str),
        hoverinfo="text", showlegend=False,
    ))

    fig.update_geos(
        scope="asia",
        center=dict(lat=22, lon=80), projection_scale=5.2,
        showland=True, landcolor="#0d1120", showocean=True, oceancolor="#070a13",
        showcountries=True, countrycolor="rgba(255,255,255,0.12)",
        showlakes=False, bgcolor="rgba(0,0,0,0)", showframe=False,
    )
    fig.update_layout(**BASE_LAYOUT, height=height, geo=dict(bgcolor="rgba(0,0,0,0)"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
