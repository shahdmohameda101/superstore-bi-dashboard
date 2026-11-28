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

st.write("Rows after filtering:", len(filtered))
st.dataframe(filtered.head(20))