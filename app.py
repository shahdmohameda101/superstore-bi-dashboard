# from pathlib import Path

# import pandas as pd
# import streamlit as st

# st.set_page_config(page_title="Superstore BI Dashboard", layout="wide")

# DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"


# def parse_dates(s):
#     slash = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
#     dash = pd.to_datetime(s, format="%d-%m-%Y", errors="coerce")
#     return slash.fillna(dash)


# @st.cache_data
# def load_data():
#     df = pd.read_csv(DATA_PATH)
#     df["sales"] = pd.to_numeric(
#         df["sales"].astype(str).str.replace(",", "", regex=False), errors="coerce"
#     )
#     df["order_date"] = parse_dates(df["order_date"])
#     df["ship_date"] = parse_dates(df["ship_date"])
#     return df.dropna(subset=["order_date", "sales"])


# df = load_data()

# st.title("Superstore BI Dashboard")
# st.write("Rows:", df.shape[0], "| Columns:", df.shape[1])
# st.dataframe(df.head(20))
# st.write(df.dtypes.astype(str))

from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Superstore BI Dashboard", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"


def parse_dates(s):
    slash = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    dash = pd.to_datetime(s, format="%d-%m-%Y", errors="coerce")
    return slash.fillna(dash)


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["sales"] = pd.to_numeric(
        df["sales"].astype(str).str.replace(",", "", regex=False), errors="coerce"
    )
    df["order_date"] = parse_dates(df["order_date"])
    df["ship_date"] = parse_dates(df["ship_date"])
    return df.dropna(subset=["order_date", "sales"])


df = load_data()

st.title("Superstore BI Dashboard")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()
date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

all_markets = sorted(df["market"].unique())
markets = st.sidebar.multiselect("Market", all_markets, default=all_markets)

all_categories = sorted(df["category"].unique())
categories = st.sidebar.multiselect("Category", all_categories, default=all_categories)

# date_input returns 1 value while the user is still picking the end date
if len(date_range) != 2:
    st.info("Select both a start and an end date.")
    st.stop()

start_date, end_date = date_range

# ---------- Apply filters ----------
filtered = df[
    (df["order_date"] >= pd.Timestamp(start_date))
    & (df["order_date"] <= pd.Timestamp(end_date))
    & (df["market"].isin(markets))
    & (df["category"].isin(categories))
]

# ---------- Empty state ----------
if filtered.empty:
    st.warning("No data matches the selected filters. Try widening your selection.")
    st.stop()

# ---------- KPIs ----------
def compute_kpis(d):
    sales = d["sales"].sum()
    profit = d["profit"].sum()
    orders = d["order_id"].nunique()
    margin = profit / sales * 100 if sales else 0
    aov = sales / orders if orders else 0
    return sales, profit, margin, orders, aov


# previous period = same length, right before the selected range
period_days = (pd.Timestamp(end_date) - pd.Timestamp(start_date)).days + 1
prev_start = pd.Timestamp(start_date) - pd.Timedelta(days=period_days)
prev_end = pd.Timestamp(start_date) - pd.Timedelta(days=1)

prev_df = df[
    (df["order_date"] >= prev_start)
    & (df["order_date"] <= prev_end)
    & (df["market"].isin(markets))
    & (df["category"].isin(categories))
]

cur = compute_kpis(filtered)
prev = compute_kpis(prev_df) if not prev_df.empty else None


def pct_delta(cur_val, prev_val):
    if prev is None or prev_val == 0:
        return None
    return f"{(cur_val - prev_val) / abs(prev_val) * 100:+.1f}%"


def pp_delta(cur_val, prev_val):
    if prev is None:
        return None
    return f"{cur_val - prev_val:+.1f} pp"


c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"${cur[0]:,.0f}", pct_delta(cur[0], prev[0] if prev else 0))
c2.metric("Total Profit", f"${cur[1]:,.0f}", pct_delta(cur[1], prev[1] if prev else 0))
c3.metric("Profit Margin", f"{cur[2]:.1f}%", pp_delta(cur[2], prev[2] if prev else 0))
c4.metric("Orders", f"{cur[3]:,}", pct_delta(cur[3], prev[3] if prev else 0))
c5.metric("Avg Order Value", f"${cur[4]:,.0f}", pct_delta(cur[4], prev[4] if prev else 0))

st.caption(
    f"Delta compares with the previous {period_days} days "
    f"({prev_start.date()} to {prev_end.date()})."
)
# ---------- Charts ----------
st.divider()

# 1) Trend: monthly sales
monthly = (
    filtered.set_index("order_date")
    .resample("MS")[["sales", "profit"]]
    .sum()
    .reset_index()
)
fig_trend = px.line(
    monthly,
    x="order_date",
    y="sales",
    markers=True,
    title="Monthly Sales Trend",
    labels={"order_date": "Month", "sales": "Sales ($)"},
)
st.plotly_chart(fig_trend, use_container_width=True)

col_left, col_right = st.columns(2)

# 2) Comparison: sales and profit by market
by_market = (
    filtered.groupby("market")[["sales", "profit"]]
    .sum()
    .reset_index()
    .sort_values("sales", ascending=False)
)
fig_market = px.bar(
    by_market,
    x="market",
    y=["sales", "profit"],
    barmode="group",
    title="Sales vs Profit by Market",
    labels={"value": "Amount ($)", "market": "Market", "variable": "Metric"},
)
col_left.plotly_chart(fig_market, use_container_width=True)

# 3) Relationship: discount vs profit
sample = filtered.sample(n=min(len(filtered), 5000), random_state=42)
fig_scatter = px.scatter(
    sample,
    x="discount",
    y="profit",
    color="category",
    opacity=0.5,
    trendline="ols" if len(sample) > 2 else None,
    title="Discount vs Profit (sample of up to 5,000 orders)",
    labels={"discount": "Discount", "profit": "Profit ($)"},
)
col_right.plotly_chart(fig_scatter, use_container_width=True)
# ---------- Automated insight ----------
st.divider()
st.subheader("Key Insights")

total_sales = filtered["sales"].sum()
top_market = by_market.iloc[0]
market_share = top_market["sales"] / total_sales * 100 if total_sales else 0

cat = filtered.groupby("category")[["sales", "profit"]].sum()
cat["margin"] = cat["profit"] / cat["sales"].replace(0, pd.NA) * 100
cat = cat.dropna(subset=["margin"])

insights = [
    f"**{top_market['market']}** is the top market with "
    f"**{market_share:.1f}%** of sales (${top_market['sales']:,.0f})."
]

if len(cat) > 1:
    best, worst = cat["margin"].idxmax(), cat["margin"].idxmin()
    insights.append(
        f"**{best}** has the best profit margin (**{cat.loc[best, 'margin']:.1f}%**), "
        f"while **{worst}** has the lowest (**{cat.loc[worst, 'margin']:.1f}%**)."
    )

high_disc = filtered[filtered["discount"] >= 0.3]
low_disc = filtered[filtered["discount"] < 0.3]
if not high_disc.empty and not low_disc.empty:
    insights.append(
        f"Order lines with a discount of **30% or more** average "
        f"**${high_disc['profit'].mean():,.0f}** profit, versus "
        f"**${low_disc['profit'].mean():,.0f}** for lower discounts."
    )

st.info("\n\n".join(f"• {line}" for line in insights))

# ---------- Download ----------
st.download_button(
    label="Download filtered data (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="superstore_filtered.csv",
    mime="text/csv",
)