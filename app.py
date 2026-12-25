
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================
st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
ORDERS_FILE = BASE_DIR / "cleaned_orders.csv"
EXPERIMENT_FILE = BASE_DIR / "experiment_assignment.csv"

# ==================================================
# 2. CUSTOM DASHBOARD THEME
# ==================================================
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
.kpi-card {
    background: linear-gradient(135deg, #202747, #252044);
    border: 1px solid #41466d;
    border-radius: 15px;
    padding: 20px;
    min-height: 115px;
}
.kpi-label {
    color: #b9c0df;
    font-size: 14px;
}
.kpi-value {
    color: #ffffff;
    font-size: 27px;
    font-weight: 700;
    margin-top: 8px;
}
div[data-testid="stMetric"] {
    background: #202747;
    border: 1px solid #41466d;
    padding: 15px;
    border-radius: 12px;
}
.small-note {
    color: #aab3d1;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# 3. LOAD DATA
# ==================================================
@st.cache_data
def load_data():

    if not ORDERS_FILE.exists():
        raise FileNotFoundError(
            "cleaned_orders.csv is missing. "
            "Upload it beside app.py in GitHub."
        )

    if ORDERS_FILE.stat().st_size == 0:
        raise ValueError("cleaned_orders.csv is empty.")

    orders = pd.read_csv(ORDERS_FILE)

    if orders.empty:
        raise ValueError("No order records found.")

    required = [
        "order_id",
        "customer_id",
        "city",
        "created_at_ist",
        "order_hour",
        "hour_band",
        "gmv",
        "discount",
        "delivery_fee",
        "rider_cost",
        "net_revenue",
        "contribution_margin"
    ]

    missing = [c for c in required if c not in orders.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"],
        errors="coerce"
    )

    numeric_cols = [
        "order_hour",
        "gmv",
        "discount",
        "delivery_fee",
        "rider_cost",
        "net_revenue",
        "contribution_margin"
    ]

    for col in numeric_cols:
        orders[col] = pd.to_numeric(
            orders[col],
            errors="coerce"
        )

    orders = orders.dropna(
        subset=["order_id", "created_at_ist"]
    )

    orders["night_day"] = orders["order_hour"].apply(
        lambda h: "Night"
        if pd.notna(h) and 0 <= h <= 3
        else "Day"
    )

    orders["order_week"] = (
        orders["created_at_ist"]
        .dt.to_period("W")
        .astype(str)
    )

    if "is_on_time" in orders.columns:
        orders["is_on_time"] = (
            orders["is_on_time"]
            .astype(str)
            .str.lower()
            .map({
                "true": True,
                "false": False,
                "1": True,
                "0": False
            })
        )

    experiment = pd.DataFrame()

    if (
        EXPERIMENT_FILE.exists()
        and EXPERIMENT_FILE.stat().st_size > 0
    ):
        experiment = pd.read_csv(EXPERIMENT_FILE)

    return orders, experiment


try:
    orders, experiment = load_data()

except Exception as error:
    st.error(f"Data loading error: {error}")
    st.stop()

# ==================================================
# 4. HEADER
# ==================================================
st.title("🌙 ZIPTTO NIGHT OWL")

st.subheader(
    "Are late-night orders making or losing money?"
)

st.caption(
    "Night = 00:00–04:00 IST | "
    "Business analysis since 28 September 2026"
)

st.divider()

# ==================================================
# 5. SIDEBAR FILTERS
# ==================================================
st.sidebar.title("🎛️ Dashboard Filters")

st.sidebar.caption(
    "Leave a filter empty to include ALL values."
)

cities = sorted(
    orders["city"].dropna().unique().tolist()
)

weeks = sorted(
    orders["order_week"].dropna().unique().tolist()
)

bands = sorted(
    orders["hour_band"].dropna().unique().tolist()
)

# Empty selection means ALL.
# This keeps the sidebar clean without dozens of tags.

selected_cities = st.sidebar.multiselect(
    "Select City",
    options=cities,
    default=[],
    placeholder="All Cities",
    key="city_filter"
)

selected_weeks = st.sidebar.multiselect(
    "Select Week",
    options=weeks,
    default=[],
    placeholder="All Weeks",
    key="week_filter"
)

selected_bands = st.sidebar.multiselect(
    "Select Hour Band",
    options=bands,
    default=[],
    placeholder="All Hour Bands",
    key="band_filter"
)

st.sidebar.caption(
    "✓ All Cities" if not selected_cities
    else f"{len(selected_cities)} cities selected"
)

st.sidebar.caption(
    "✓ All Weeks" if not selected_weeks
    else f"{len(selected_weeks)} weeks selected"
)

st.sidebar.caption(
    "✓ All Hour Bands" if not selected_bands
    else f"{len(selected_bands)} hour bands selected"
)

experiment_groups = []

if (
    not experiment.empty
    and "experiment_group" in experiment.columns
):
    experiment_groups = sorted(
        experiment["experiment_group"]
        .dropna()
        .unique()
        .tolist()
    )

selected_group = st.sidebar.selectbox(
    "Experiment Group",
    options=["All"] + experiment_groups,
    index=0
)

# ==================================================
# 6. APPLY FILTERS
# ==================================================
def apply_filters(data, include_hour_band=True):

    result = data.copy()

    if selected_cities:
        result = result[
            result["city"].isin(selected_cities)
        ]

    if selected_weeks:
        result = result[
            result["order_week"].isin(selected_weeks)
        ]

    if include_hour_band and selected_bands:
        result = result[
            result["hour_band"].isin(selected_bands)
        ]

    return result


filtered = apply_filters(orders)

# Apply experiment group to business data only
if selected_group != "All":

    if (
        not experiment.empty
        and "customer_id" in experiment.columns
        and "experiment_group" in experiment.columns
    ):

        group_customers = experiment.loc[
            experiment["experiment_group"] == selected_group,
            "customer_id"
        ]

        filtered = filtered[
            filtered["customer_id"].isin(group_customers)
        ]

# ==================================================
# 7. KPI CARDS
# ==================================================
st.subheader("📊 Business Overview")

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

avg_aov = (
    filtered["gmv"].mean()
    if total_orders else 0
)

total_cm = filtered["contribution_margin"].sum()

cm_per_order = (
    total_cm / total_orders
    if total_orders else 0
)

if "is_on_time" in filtered.columns:
    on_time_rate = (
        filtered["is_on_time"].mean() * 100
    )
else:
    on_time_rate = 0

night_share = (
    (filtered["night_day"] == "Night").sum()
    / total_orders * 100
    if total_orders else 0
)

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Orders", f"{total_orders:,}")

k2.metric("Total GMV", f"₹{total_gmv:,.0f}")

k3.metric("Average Order Value", f"₹{avg_aov:,.2f}")

k4.metric("Contribution / Order", f"₹{cm_per_order:,.2f}")

k5, k6 = st.columns(2)

k5.metric("Night Order Share", f"{night_share:.2f}%")

k6.metric("On-time Delivery", f"{on_time_rate:.2f}%")

st.divider()

# ==================================================
# 8. NIGHT VS DAY COMPARISON
# ==================================================
st.subheader("🌙 Night vs ☀️ Day Performance")

# Hour band filter intentionally ignored here
# to keep Night and Day comparison visible.

comparison_data = apply_filters(
    orders,
    include_hour_band=False
)

if selected_group != "All" and not experiment.empty:

    group_customers = experiment.loc[
        experiment["experiment_group"] == selected_group,
        "customer_id"
    ]

    comparison_data = comparison_data[
        comparison_data["customer_id"].isin(group_customers)
    ]

comparison = comparison_data.groupby(
    "night_day"
).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    aov=("gmv", "mean"),
    contribution=("contribution_margin", "sum")
).reset_index()

comparison["cm_per_order"] = (
    comparison["contribution"]
    / comparison["orders"]
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        comparison,
        x="night_day",
        y="orders",
        color="night_day",
        title="Night vs Day Orders",
        text_auto=True,
        color_discrete_map={
            "Night": "#9b7cff",
            "Day": "#27d6c5"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    fig = px.bar(
        comparison,
        x="night_day",
        y="cm_per_order",
        color="night_day",
        title="Contribution Margin per Order",
        text_auto=".2f",
        color_discrete_map={
            "Night": "#9b7cff",
            "Day": "#27d6c5"
        }
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="white"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.dataframe(
    comparison.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()

# ==================================================
# 9. CITY PROFITABILITY
# ==================================================
st.subheader("🏙️ City-wise Profitability")

city_data = filtered.groupby(
    ["city", "night_day"]
).agg(
    orders=("order_id", "count"),
    contribution=("contribution_margin", "sum")
).reset_index()

city_data["cm_per_order"] = (
    city_data["contribution"]
    / city_data["orders"]
)

fig = px.bar(
    city_data,
    x="cm_per_order",
    y="city",
    color="night_day",
    barmode="group",
    orientation="h",
    title="Contribution Margin per Order by City",
    color_discrete_map={
        "Night": "#9b7cff",
        "Day": "#27d6c5"
    }
)

fig.add_vline(
    x=0,
    line_dash="dash",
    line_color="white"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# ==================================================
# 10. WEEKLY ORDER TREND
# ==================================================
st.subheader("📈 Weekly Order Trend")

weekly = filtered.groupby(
    ["order_week", "night_day"]
).size().reset_index(name="orders")

fig = px.line(
    weekly,
    x="order_week",
    y="orders",
    color="night_day",
    markers=True,
    title="Weekly Night and Day Orders",
    color_discrete_map={
        "Night": "#9b7cff",
        "Day": "#27d6c5"
    }
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# ==================================================
# 11. EXPERIMENT ANALYSIS
# ==================================================
st.subheader("🧪 Free Delivery Experiment")

if (
    not experiment.empty
    and "customer_id" in experiment.columns
    and "experiment_group" in experiment.columns
):

    exp_orders = orders.copy()

    if selected_cities:
        exp_orders = exp_orders[
            exp_orders["city"].isin(selected_cities)
        ]

    if selected_weeks:
        exp_orders = exp_orders[
            exp_orders["order_week"].isin(selected_weeks)
        ]

    night_exp_orders = exp_orders[
        exp_orders["night_day"] == "Night"
    ]

    user_results = night_exp_orders.groupby(
        "customer_id"
    ).agg(
        night_orders=("order_id", "count"),
        night_gmv=("gmv", "sum"),
        contribution=("contribution_margin", "sum")
    ).reset_index()

    experiment_view = experiment[
        ["customer_id", "experiment_group"]
    ].drop_duplicates("customer_id").copy()

    experiment_view = experiment_view.merge(
        user_results,
        on="customer_id",
        how="left"
    )

    experiment_view[
        ["night_orders", "night_gmv", "contribution"]
    ] = experiment_view[
        ["night_orders", "night_gmv", "contribution"]
    ].fillna(0)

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
        / exp_summary["total_night_orders"].replace(0, pd.NA)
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

else:

    st.info(
        "Experiment data unavailable. "
        "Check experiment_assignment.csv."
    )

st.divider()

# ==================================================
# 12. ORDER LEVEL DRILL DOWN
# ==================================================
st.subheader("🔎 Order-Level Drill-down")

search = st.text_input(
    "Search by Order ID or Customer ID"
)

if search:

    mask = (
        filtered["order_id"].astype(str).str.contains(
            search,
            case=False,
            na=False
        )
        |
        filtered["customer_id"].astype(str).str.contains(
            search,
            case=False,
            na=False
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
        "Enter an Order ID or Customer ID to search."
    )

# ==================================================
# 13. FOOTER
# ==================================================
st.divider()

st.caption(
    "Zippto Night Owl | Data Analyst Project | "
    "Night = 00:00–04:00 IST | "
    "Built using Python, Pandas, Plotly and Streamlit"
)
