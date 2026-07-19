# 🛒 Quick Commerce Business Analytics — v4

A redesigned executive dashboard for quick-commerce business data, restyled
to match a dark, neon-gradient "SaaS analytics" look: top navbar, glowing
KPI cards, a revenue/engagement line chart, a delivery-performance donut,
a monthly sales combo chart, a store-network map, a live activity feed, and
a top-products list.

## ✨ What's new vs. the original project

- **Complete visual redesign** (`assets/style.css`) — dark navy background,
  glassy cards, glowing accent borders, gradient KPI badges.
- **New component set** (`components/`): `navbar.py`, `kpi_cards.py`,
  `charts.py`, `activity.py`, `products_list.py`, `sidebar.py`.
- **Works out of the box, no database setup required.** `database/connection.py`
  tries a live MySQL connection first; if one isn't available it transparently
  falls back to an in-memory SQLite database pre-loaded with realistic sample
  data (`utils/mock_data.py`), so the dashboard always renders. A small pill
  in the header tells you which data source is active.
- **Pandas-driven aggregation** (`utils/analytics.py`) so store/category
  filters in the sidebar apply consistently across every card, chart, and
  KPI, including period-over-period % change badges.
- Removed the old `venv/` folder, `__pycache__` files, and duplicate
  `app.py` / `app_v2.py` / `app_v3.py` versions — this is a single, clean
  entry point (`app.py`).

## 🚀 Run it

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

## 🔌 Connect your own MySQL database (optional)

By default the app uses generated sample data. To point it at a real
`quick_commerce_db` (with an `analytics_view` table matching the schema
below), set these environment variables before running:

```bash
export DB_USER=root
export DB_PASSWORD=your_password
export DB_HOST=localhost
export DB_PORT=3306
export DB_NAME=quick_commerce_db
```

Expected `analytics_view` columns: `Order_ID, Customer_ID, Order_Date,
Store_Name, Category, Product_Name, Quantity, Unit_Price, Revenue, Profit,
Payment_Method, Customer_Rating, Delivery_Status`.

## 📁 Project structure

```
app.py                     # main Streamlit entry point
assets/style.css           # dark, glowing dashboard theme
components/                # navbar, KPI cards, charts, activity, products, sidebar
database/connection.py     # MySQL-first, SQLite-mock-fallback connector
utils/queries.py           # SQL reference queries (SQLite/MySQL compatible)
utils/mock_data.py         # sample data generator + in-memory SQLite loader
utils/analytics.py         # filtering + period-over-period delta helpers
data/store_locations.csv   # lat/lon for the store-network map
```
