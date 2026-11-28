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
st.write("Rows:", df.shape[0], "| Columns:", df.shape[1])
st.dataframe(df.head(20))
st.write(df.dtypes.astype(str))