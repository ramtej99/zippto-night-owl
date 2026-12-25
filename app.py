
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# 1. PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
ORDERS_FILE = BASE_DIR / "cleaned_orders.csv"
EXPERIMENT_FILE = BASE_DIR / "experiment_assignment.csv"

# =====================================================
# 2. CUSTOM THEME
# =====================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b1020, #15152d, #101b2d);
    color: #f5f5ff;
}
[data-testid="stSidebar"] {
    background: #11182b;
}
h1, h2, h3 {
    color: #f5f5ff !important;
}
[data-testid="stMetric"] {
    background: #202747;
    border: 1px solid #41466d;
    padding: 15px;
    border-radius: 12px;
}
.stButton button {
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    if not ORDERS_FILE.exists():
        raise FileNotFoundError("cleaned_orders.csv not found.")

    orders = pd.read_csv(ORDERS_FILE)

    required = [
        "order_id", "customer_id", "city", "created_at_ist",
        "order_hour", "hour_band", "gmv", "discount",
        "delivery_fee", "rider_cost", "net_revenue",
        "contribution_margin", "is_on_time"
    ]

    missing = [c for c in required if c not in orders.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"], errors="coerce"
    )

    numeric_cols = [
        "order_hour", "gmv", "discount", "delivery_fee",
        "rider_cost", "net_revenue", "contribution_margin"
    ]

    for col in numeric_cols:
        orders[col] = pd.to_numeric(orders[col], errors="coerce")

    orders = orders.dropna(
        subset=["order_id", "customer_id", "city", "created_at_ist"]
    ).copy()

    # Official definition: Night = 00:00–04:00 IST
    orders["night_day"] = orders["order_hour"].apply(
        lambda h: "Night" if 0 <= h <= 3 else "Day"
    )

    orders["order_week"] = (
        orders["created_at_ist"]
        .dt.to_period("W")
        .astype(str)
    )

    orders["is_on_time"] = (
        orders["is_on_time"].astype(str).str.lower()
        .map({
            "true": True,
            "false": False,
            "1": True,
            "0": False
        })
    )

    experiment = pd.DataFrame()

    if EXPERIMENT_FILE.exists():
        experiment = pd.read_csv(EXPERIMENT_FILE)

        required_exp = ["customer_id", "experiment_group"]
        missing_exp = [
            c for c in required_exp if c not in experiment.columns
        ]

        if missing_exp:
            raise ValueError(
                f"Missing experiment columns: {missing_exp}"
            )

        experiment = experiment.drop_duplicates("customer_id")

    return orders, experiment


try:
    orders, experiment = load_data()
except Exception as e:
    st.error(f"Data loading error: {e}")
    st.stop()

# =====================================================
# 4. HEADER
# =====================================================
st.title("🌙 ZIPTTO NIGHT OWL")
st.subheader("Are late-night orders making or losing money?")

st.caption(
    "10-minute grocery delivery | Night = 00:00–04:00 IST | "
    "Since launch: 28 September 2026"
)

st.divider()

# =====================================================
# 5. SIDEBAR FILTERS
# =====================================================
st.sidebar.title("🎛️ Dashboard Filters")

cities = sorted(orders["city"].dropna().unique().tolist())
weeks = sorted(orders["order_week"].dropna().unique().tolist())
bands = sorted(orders["hour_band"].dropna().unique().tolist())

# ALL CITIES
all_cities = st.sidebar.checkbox(
    "🌍 All Cities",
    value=True,
    key="all_cities"
)

if all_cities:
    selected_cities = cities
    st.sidebar.caption("Showing: All Cities")
else:
    selected_cities = st.sidebar.multiselect(
        "Select Cities",
        options=cities,
        default=cities,
        key="selected_cities"
    )

# ALL WEEKS
all_weeks = st.sidebar.checkbox(
    "📅 All Weeks",
    value=True,
    key="all_weeks"
)

if all_weeks:
    selected_weeks = weeks
    st.sidebar.caption("Showing: All Weeks")
else:
    selected_weeks = st.sidebar.multiselect(
        "Select Weeks",
        options=weeks,
        default=weeks,
        key="selected_weeks"
    )

# ALL HOUR BANDS
all_bands = st.sidebar.checkbox(
    "🕒 All Hour Bands",
    value=True,
    key="all_bands"
)

if all_bands:
    selected_bands = bands
    st.sidebar.caption("Showing: All Hour Bands")
else:
    selected_bands = st.sidebar.multiselect(
        "Select Hour Bands",
        options=bands,
        default=bands,
        key="selected_bands"
    )

# EXPERIMENT GROUP
group_options = ["All"]

if not experiment.empty:
    group_options += sorted(
        experiment["experiment_group"].dropna().unique().tolist()
    )

selected_group = st.sidebar.selectbox(
    "🧪 Experiment Group",
    options=group_options
)

# =====================================================
# 6. FILTER BUSINESS DATA
# =====================================================
filtered = orders[
    orders["city"].isin(selected_cities)
    & orders["order_week"].isin(selected_weeks)
    & orders["hour_band"].isin(selected_bands)
].copy()

if selected_group != "All" and not experiment.empty:
    selected_customers = experiment.loc[
        experiment["experiment_group"] == selected_group,
        "customer_id"
    ]

    filtered = filtered[
        filtered["customer_id"].isin(selected_customers)
    ]

if filtered.empty:
    st.warning("No orders found for the selected filters.")
    st.stop()

# =====================================================
# 7. BUSINESS OVERVIEW
# =====================================================
st.subheader("📊 Business Overview")

total_orders = filtered["order_id"].nunique()
total_gmv = filtered["gmv"].sum()
avg_aov = filtered["gmv"].mean()
total_cm = filtered["contribution_margin"].sum()

cm_per_order = (
    total_cm / total_orders if total_orders else 0
)

on_time_rate = (
    filtered["is_on_time"].mean() * 100
    if filtered["is_on_time"].notna().any()
    else 0
)

night_orders = filtered[
    filtered["night_day"] == "Night"
]

night_share = (
    len(night_orders) / total_orders * 100
    if total_orders else 0
)

night_customer_counts = (
    night_orders.groupby("customer_id")["order_id"].nunique()
)

night_repeat_rate = (
    (night_customer_counts >= 2).sum()
    / len(night_customer_counts) * 100
    if len(night_customer_counts) else 0
)

k1, k2, k3 = st.columns(3)

k1.metric("Total Orders", f"{total_orders:,}")
k2.metric("Total GMV", f"₹{total_gmv:,.0f}")
k3.metric("Average Order Value", f"₹{avg_aov:,.2f}")

k4, k5, k6 = st.columns(3)

k4.metric("Contribution / Order", f"₹{cm_per_order:,.2f}")
k5.metric("Night Order Share", f"{night_share:.2f}%")
k6.metric("On-time Delivery", f"{on_time_rate:.2f}%")

st.metric("🌙 Night Repeat Rate", f"{night_repeat_rate:.2f}%")

st.caption(
    "Night repeat rate = customers with 2 or more night orders "
    "divided by customers with at least 1 night order."
)

st.divider()

# =====================================================
# 8. NIGHT VS DAY COMPARISON
# =====================================================
st.subheader("🌙 Night vs ☀️ Day Performance")

# This comparison intentionally ignores the hour-band filter.
comparison_data = orders[
    orders["city"].isin(selected_cities)
    & orders["order_week"].isin(selected_weeks)
].copy()

if selected_group != "All" and not experiment.empty:
    selected_customers = experiment.loc[
        experiment["experiment_group"] == selected_group,
        "customer_id"
    ]

    comparison_data = comparison_data[
        comparison_data["customer_id"].isin(selected_customers)
    ]

comparison = comparison_data.groupby("night_day").agg(
    orders=("order_id", "nunique"),
    gmv=("gmv", "sum"),
    aov=("gmv", "mean"),
    contribution=("contribution_margin", "sum")
).reset_index()

comparison["cm_per_order"] = (
    comparison["contribution"] / comparison["orders"]
)

left, right = st.columns(2)

with left:
    fig = px.bar(
        comparison,
        x="night_day",
        y="orders",
        color="night_day",
        title="Orders: Night vs Day",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        comparison,
        x="night_day",
        y="cm_per_order",
        color="night_day",
        title="Contribution Margin per Order",
        text_auto=".2f"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    comparison.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# 9. CITY PROFITABILITY
# =====================================================
st.subheader("🏙️ City-wise Profitability")

city_summary = filtered.groupby(
    ["city", "night_day"]
).agg(
    orders=("order_id", "nunique"),
    gmv=("gmv", "sum"),
    contribution=("contribution_margin", "sum")
).reset_index()

city_summary["cm_per_order"] = (
    city_summary["contribution"] / city_summary["orders"]
)

fig = px.bar(
    city_summary,
    x="city",
    y="cm_per_order",
    color="night_day",
    barmode="group",
    title="Contribution Margin per Order by City"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    city_summary.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# 10. WEEKLY TREND
# =====================================================
st.subheader("📅 Weekly Order Trend")

weekly = filtered.groupby(
    ["order_week", "night_day"]
).agg(
    orders=("order_id", "nunique"),
    gmv=("gmv", "sum"),
    contribution=("contribution_margin", "sum")
).reset_index()

fig = px.line(
    weekly,
    x="order_week",
    y="orders",
    color="night_day",
    markers=True,
    title="Weekly Orders: Night vs Day"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# 11. EXPERIMENT ANALYSIS
# =====================================================
st.subheader("🧪 Free Delivery Experiment")

if not experiment.empty:

    exp_orders = orders[
        orders["city"].isin(selected_cities)
        & orders["order_week"].isin(selected_weeks)
        & (orders["night_day"] == "Night")
    ].copy()

    user_results = exp_orders.groupby("customer_id").agg(
        night_orders=("order_id", "nunique"),
        night_gmv=("gmv", "sum"),
        contribution=("contribution_margin", "sum")
    ).reset_index()

    experiment_view = experiment.copy()

    if "city" in experiment_view.columns:
        experiment_view = experiment_view[
            experiment_view["city"].isin(selected_cities)
        ]

    experiment_view = experiment_view.merge(
        user_results,
        on="customer_id",
        how="left"
    )

    for col in [
        "night_orders", "night_gmv", "contribution"
    ]:
        experiment_view[col] = experiment_view[col].fillna(0)

    if selected_group != "All":
        experiment_view = experiment_view[
            experiment_view["experiment_group"] == selected_group
        ]

    exp_summary = experiment_view.groupby(
        "experiment_group"
    ).agg(
        assigned_users=("customer_id", "nunique"),
        users_with_night_orders=(
            "night_orders",
            lambda x: (x > 0).sum()
        ),
        total_night_orders=("night_orders", "sum"),
        total_night_gmv=("night_gmv", "sum"),
        total_contribution=("contribution", "sum")
    ).reset_index()

    exp_summary["orders_per_user"] = (
        exp_summary["total_night_orders"]
        / exp_summary["assigned_users"]
    )

    exp_summary["conversion_pct"] = (
        exp_summary["users_with_night_orders"]
        / exp_summary["assigned_users"] * 100
    )

    exp_summary["cm_per_order"] = (
        exp_summary["total_contribution"]
        / exp_summary["total_night_orders"].replace(0, float("nan"))
    )

    exp_summary["cm_per_assigned_user"] = (
        exp_summary["total_contribution"]
        / exp_summary["assigned_users"]
    )

    st.dataframe(
        exp_summary.round(3),
        use_container_width=True,
        hide_index=True
    )

    if selected_group == "All" and len(exp_summary) == 2:

        control = exp_summary[
            exp_summary["experiment_group"] == "control"
        ]

        treatment = exp_summary[
            exp_summary["experiment_group"] == "free_delivery"
        ]

        if not control.empty and not treatment.empty:

            control_rate = control["orders_per_user"].iloc[0]
            treatment_rate = treatment["orders_per_user"].iloc[0]

            lift = (
                (treatment_rate / control_rate) - 1
            ) * 100 if control_rate else 0

            st.metric(
                "Free Delivery Order Frequency Lift",
                f"{lift:.2f}%"
            )

            st.caption(
                "Frequency lift = change in night orders per assigned user "
                "for free delivery compared with control."
            )

else:
    st.warning(
        "Experiment file not found. Add experiment_assignment.csv "
        "beside app.py."
    )

st.divider()

# =====================================================
# 12. ORDER-LEVEL DRILL-DOWN
# =====================================================
st.subheader("🔎 Order-Level Drill-down")

search = st.text_input(
    "Search by Order ID or Customer ID"
)

if search:

    mask = (
        filtered["order_id"].astype(str).str.contains(
            search, case=False, na=False
        )
        |
        filtered["customer_id"].astype(str).str.contains(
            search, case=False, na=False
        )
    )

    result = filtered[mask]

    st.write(f"Matching records: {len(result)}")

    st.dataframe(
        result.head(500),
        use_container_width=True,
        hide_index=True
    )

else:
    st.caption(
        "Enter an Order ID or Customer ID to view matching orders."
    )

# =====================================================
# 13. FOOTER
# =====================================================
st.divider()

st.caption(
    "Zippto Night Owl | Data Analyst Project | "
    "Python • Pandas • Plotly • Streamlit"
)
