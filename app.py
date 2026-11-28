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