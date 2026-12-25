from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

BASE = Path(__file__).resolve().parent
ORDERS_FILE = BASE / "cleaned_orders.csv"
EXPERIMENT_FILE = BASE / "experiment_assignment.csv"

st.set_page_config(page_title="Zippto Night Owl", page_icon="🌙", layout="wide")
st.title("🌙 Zippto Night Owl")
st.caption("Are late-night orders making or losing money? | Night = 00:00–04:00 IST")

@st.cache_data
def load_data():
    if not ORDERS_FILE.exists():
        return None, None
    df = pd.read_csv(ORDERS_FILE)
    exp = pd.read_csv(EXPERIMENT_FILE) if EXPERIMENT_FILE.exists() else pd.DataFrame()
    return df, exp

df, exp = load_data()
if df is None:
    st.error("Missing cleaned_orders.csv. Add your Colab export beside app.py.")
    st.stop()

# Normalise common column names and parse the timestamp.
if "created_at_ist" in df.columns:
    df["created_at_ist"] = pd.to_datetime(df["created_at_ist"], errors="coerce")
    date_col = "created_at_ist"
elif "created_at" in df.columns:
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    date_col = "created_at"
else:
    st.error("Expected created_at_ist or created_at timestamp column.")
    st.stop()

if "night_day" not in df.columns:
    if "order_hour" in df.columns:
        df["night_day"] = pd.to_numeric(df["order_hour"], errors="coerce").between(0, 3).map({True:"Night", False:"Day"})
    else:
        df["night_day"] = df[date_col].dt.hour.between(0, 3).map({True:"Night", False:"Day"})

if "order_week" not in df.columns:
    df["order_week"] = df[date_col].dt.to_period("W").astype(str)

# Filter controls
st.sidebar.header("Filters")
cities = sorted(df["city"].dropna().astype(str).unique()) if "city" in df else []
selected_cities = st.sidebar.multiselect("City", cities, default=cities)
bands = sorted(df["hour_band"].dropna().astype(str).unique()) if "hour_band" in df else []
selected_bands = st.sidebar.multiselect("Hour band", bands, default=bands)
weeks = sorted(df["order_week"].dropna().astype(str).unique())
selected_weeks = st.sidebar.multiselect("Week", weeks, default=weeks)

f = df.copy()
if selected_cities and "city" in f:
    f = f[f["city"].astype(str).isin(selected_cities)]
if selected_bands and "hour_band" in f:
    f = f[f["hour_band"].astype(str).isin(selected_bands)]
if selected_weeks:
    f = f[f["order_week"].astype(str).isin(selected_weeks)]

def first_col(candidates):
    return next((c for c in candidates if c in f.columns), None)

gmv_col = first_col(["gmv"])
cm_col = first_col(["contribution_margin", "contribution_before_store"])
customer_col = first_col(["customer_id"])
order_col = first_col(["order_id"])
on_time_col = first_col(["on_time"])

orders_n = len(f)
gmv = pd.to_numeric(f[gmv_col], errors="coerce").sum() if gmv_col else 0
aov = pd.to_numeric(f[gmv_col], errors="coerce").mean() if gmv_col and orders_n else 0
cm = pd.to_numeric(f[cm_col], errors="coerce").sum() if cm_col else None
cm_order = cm / orders_n if cm is not None and orders_n else None

k = st.columns(4)
k[0].metric("Orders", f"{orders_n:,}")
k[1].metric("GMV", f"₹{gmv:,.0f}")
k[2].metric("AOV", f"₹{aov:,.2f}")
k[3].metric("Contribution / order", f"₹{cm_order:,.2f}" if cm_order is not None else "Column unavailable")

st.subheader("Night vs Day")
if "night_day" in f.columns and gmv_col:
    comp = f.groupby("night_day").agg(orders=(gmv_col, "size"), gmv=(gmv_col, "sum"), aov=(gmv_col, "mean")).reset_index()
    if cm_col:
        cm_by = f.groupby("night_day")[cm_col].sum().reset_index(name="contribution")
        comp = comp.merge(cm_by, on="night_day", how="left")
        comp["cm_per_order"] = comp["contribution"] / comp["orders"]
    st.dataframe(comp, use_container_width=True, hide_index=True)
    st.plotly_chart(px.bar(comp, x="night_day", y="orders", color="night_day", title="Orders: Night vs Day"), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("City profitability")
    if "city" in f.columns and cm_col:
        city_cm = f.groupby("city")[cm_col].sum().reset_index(name="contribution")
        city_cm["cm_per_order"] = city_cm["contribution"] / f.groupby("city").size().values
        st.plotly_chart(px.bar(city_cm.sort_values("cm_per_order"), x="cm_per_order", y="city", orientation="h",
                               color="cm_per_order", color_continuous_midpoint=0,
                               title="Contribution margin per order by city"), use_container_width=True)
    else:
        st.info("City or contribution-margin column not found in the CSV.")
with right:
    st.subheader("Weekly order trend")
    if "order_week" in f.columns:
        weekly = f.groupby(["order_week", "night_day"]).size().reset_index(name="orders")
        st.plotly_chart(px.line(weekly, x="order_week", y="orders", color="night_day",
                                markers=True, title="Weekly orders: Night vs Day"), use_container_width=True)

st.subheader("Order drill-down")
search = st.text_input("Search order ID or customer ID")
if search:
    mask = pd.Series(False, index=f.index)
    for c in ["order_id", "customer_id"]:
        if c in f.columns:
            mask |= f[c].astype(str).str.contains(search, case=False, na=False)
    st.dataframe(f[mask].head(300), use_container_width=True, hide_index=True)
else:
    st.dataframe(f.head(100), use_container_width=True, hide_index=True)

if not exp.empty:
    st.subheader("Experiment assignment data")
    st.caption("Experiment outcomes are documented in report.md. Assignment data is loaded for drill-down / extension.")
    st.dataframe(exp.head(10), use_container_width=True, hide_index=True)
