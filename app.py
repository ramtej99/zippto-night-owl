
%%writefile /content/zippto_dashboard/app.py

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =====================================================
# PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# PREMIUM UI THEME
# =====================================================
st.markdown("""
<style>
.stApp {
    background:
      radial-gradient(ellipse at 8% 0%, #252052 0%, transparent 42%),
      radial-gradient(ellipse at 92% 12%, #103d50 0%, transparent 38%),
      linear-gradient(135deg, #090d1c, #11172b 55%, #101c30);
    color: #f4f7ff;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}
h1, h2, h3, p, label {
    color: #f4f7ff !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #151b34, #101629);
    border-right: 1px solid #344568;
}
.kpi {
    background: linear-gradient(145deg, #222e50, #151d35);
    border: 1px solid rgba(130,170,255,.30);
    border-radius: 18px;
    padding: 20px 18px;
    min-height: 125px;
    box-shadow: 0 12px 28px rgba(0,0,0,.35),
                inset 0 1px 1px rgba(255,255,255,.10);
    transition: all .25s ease;
    margin-bottom: 14px;
}
.kpi:hover {
    transform: translateY(-5px);
    box-shadow: 0 18px 35px rgba(0,0,0,.45),
                0 0 18px rgba(64,190,255,.16);
}
.kpi-label {
    color: #aebcdd;
    font-size: 13px;
    letter-spacing: 1px;
    text-transform: uppercase;
}
.kpi-value {
    color: #ffffff;
    font-size: 27px;
    font-weight: 750;
    margin-top: 12px;
}
.hero {
    background: linear-gradient(110deg, #252d59, #173d58 65%, #164b57);
    border: 1px solid #526b9a;
    border-radius: 22px;
    padding: 28px;
    margin-bottom: 25px;
    box-shadow: 0 18px 40px rgba(0,0,0,.35);
}
.hero p {
    color: #cbdcff !important;
}
.section-title {
    font-size: 22px;
    font-weight: 700;
    margin: 25px 0 12px 0;
}
.insight {
    background: linear-gradient(120deg, #1d2947, #172f42);
    border: 1px solid #3b5979;
    border-radius: 15px;
    padding: 17px;
    margin: 10px 0 20px 0;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #344568;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    orders = pd.read_csv(
        "/content/zippto_dashboard/cleaned_orders.csv",
        parse_dates=["created_at_ist"]
    )

    experiment = pd.read_csv(
        "/content/zippto_dashboard/experiment_assignment.csv"
    )

    orders["week"] = (
        orders["created_at_ist"].dt.to_period("W").astype(str)
    )

    experiment["experiment_group"] = (
        experiment["experiment_group"].astype(str).str.lower().str.strip()
    )

    return orders, experiment


try:
    orders, experiment = load_data()
except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()

# =====================================================
# HEADER
# =====================================================
st.markdown("""
<div class="hero">
    <div style="font-size:14px; letter-spacing:3px; color:#9eeaff;">
        ZIPTO BUSINESS INTELLIGENCE
    </div>
    <h1 style="font-size:38px; margin:8px 0;">🌙 ZIPTO NIGHT OWL</h1>
    <p style="font-size:18px;">
        Are late-night orders making or losing money?
        &nbsp; | &nbsp; Night-time profitability command centre
    </p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# SIDEBAR FILTERS
# =====================================================
st.sidebar.title("🎛️ Dashboard Controls")
st.sidebar.caption("Explore business performance")

cities = ["All"] + sorted(orders["city"].dropna().unique().tolist())
bands = ["All", "Day", "Night"]
weeks = ["All"] + sorted(orders["week"].dropna().unique().tolist())
groups = ["All", "control", "free_delivery"]

city = st.sidebar.selectbox("🏙️ City", cities)
band = st.sidebar.selectbox("🌗 Hour Band", bands)
week = st.sidebar.selectbox("📅 Week", weeks)
group = st.sidebar.selectbox("🧪 Experiment Group", groups)

st.sidebar.markdown("---")
st.sidebar.caption("Data: Cleaned delivered orders")
st.sidebar.caption("Analysis starts: 28 September 2026")

# =====================================================
# MAIN FILTERED DATA
# Experiment filter is intentionally separate.
# =====================================================
filtered = orders.copy()

if city != "All":
    filtered = filtered[filtered["city"] == city]

if band != "All":
    filtered = filtered[filtered["hour_band"] == band]

if week != "All":
    filtered = filtered[filtered["week"] == week]

# =====================================================
# KPI CALCULATIONS
# =====================================================
total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean() if total_orders else 0
total_cm = filtered["contribution_margin"].sum()
cm_per_order = total_cm / total_orders if total_orders else 0

repeat_rate = 0
on_time_rate = 0

if total_orders > 0:
    customer_counts = filtered.groupby("customer_id")["order_id"].count()
    repeat_rate = (customer_counts >= 2).mean() * 100

    on_time_rate = (
        filtered["delivered_minutes"] <= filtered["promised_minutes"]
    ).mean() * 100

# =====================================================
# KPI CARDS
# =====================================================
st.markdown(
    '<div class="section-title">✨ Business Performance Overview</div>',
    unsafe_allow_html=True
)

kpis = [
    ("TOTAL ORDERS", f"{total_orders:,}"),
    ("TOTAL GMV", f"₹{total_gmv / 100000:.2f} L"),
    ("AVERAGE ORDER VALUE", f"₹{aov:,.2f}"),
    ("CM PER ORDER", f"₹{cm_per_order:,.2f}"),
    ("REPEAT RATE", f"{repeat_rate:.1f}%"),
    ("ON-TIME DELIVERY", f"{on_time_rate:.1f}%")
]

cols = st.columns(3)

for i, (label, value) in enumerate(kpis):
    with cols[i % 3]:
        st.markdown(
            f"""
            <div class="kpi">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

# =====================================================
# CITY PROFITABILITY
# City filter is ignored here to compare all cities.
# Week and hour-band filters are retained.
# =====================================================
st.markdown(
    '<div class="section-title">🏙️ City Profitability Comparison</div>',
    unsafe_allow_html=True
)

city_chart_data = orders.copy()

if week != "All":
    city_chart_data = city_chart_data[
        city_chart_data["week"] == week
    ]

if band != "All":
    city_chart_data = city_chart_data[
        city_chart_data["hour_band"] == band
    ]

city_data = city_chart_data.groupby("city").agg(
    orders=("order_id", "count"),
    total_cm=("contribution_margin", "sum")
).reset_index()

city_data["cm_per_order"] = (
    city_data["total_cm"] / city_data["orders"]
)

city_data = city_data.sort_values("cm_per_order")

city_data["performance"] = city_data["cm_per_order"].apply(
    lambda x: "Profit" if x >= 0 else "Loss"
)

fig_city = px.bar(
    city_data,
    x="cm_per_order",
    y="city",
    orientation="h",
    color="performance",
    color_discrete_map={
        "Profit": "#20D6A1",
        "Loss": "#FF5C78"
    },
    text=city_data["cm_per_order"].map(lambda x: f"₹{x:.2f}"),
    template="plotly_dark",
    title="Contribution Margin per Order"
)

fig_city.add_vline(
    x=0,
    line_dash="dash",
    line_color="white",
    annotation_text="Break-even"
)

fig_city.update_traces(
    textposition="outside",
    cliponaxis=False
)

fig_city.update_layout(
    height=420,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis_title="Contribution Margin per Order (₹)",
    yaxis_title="",
    showlegend=False,
    margin=dict(l=20, r=90, t=60, b=30)
)

st.plotly_chart(fig_city, use_container_width=True)

st.caption(
    "City comparison ignores the selected city filter. "
    "It respects the selected week and hour band."
)

# =====================================================
# NIGHT VS DAY COMPARISON
# Hour-band filter is ignored to show both bands.
# =====================================================
st.markdown(
    '<div class="section-title">🌗 Night vs Day Economics</div>',
    unsafe_allow_html=True
)

band_chart_data = orders.copy()

if city != "All":
    band_chart_data = band_chart_data[
        band_chart_data["city"] == city
    ]

if week != "All":
    band_chart_data = band_chart_data[
        band_chart_data["week"] == week
    ]

band_data = band_chart_data.groupby("hour_band").agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    cm=("contribution_margin", "sum")
).reindex(["Day", "Night"]).dropna().reset_index()

band_data["cm_per_order"] = (
    band_data["cm"] / band_data["orders"]
)

fig_band = px.bar(
    band_data,
    x="hour_band",
    y="cm_per_order",
    color="hour_band",
    color_discrete_map={
        "Day": "#20D6A1",
        "Night": "#FF5C78"
    },
    text=band_data["cm_per_order"].map(lambda x: f"₹{x:.2f}"),
    template="plotly_dark",
    title="Contribution Margin per Order"
)

fig_band.add_hline(
    y=0,
    line_dash="dash",
    line_color="white",
    annotation_text="Break-even"
)

fig_band.update_traces(textposition="outside")

fig_band.update_layout(
    height=400,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis_title="Hour Band",
    yaxis_title="CM per Order (₹)",
    showlegend=False
)

st.plotly_chart(fig_band, use_container_width=True)

st.caption(
    "Night vs Day comparison ignores the selected hour-band filter. "
    "It respects the selected city and week."
)

# =====================================================
# WEEKLY ORDER TREND
# Hour-band filter is ignored to show both lines.
# =====================================================
st.markdown(
    '<div class="section-title">📈 Weekly Order Trends</div>',
    unsafe_allow_html=True
)

weekly_data = orders.copy()

if city != "All":
    weekly_data = weekly_data[weekly_data["city"] == city]

if week != "All":
    weekly_data = weekly_data[weekly_data["week"] == week]

weekly = (
    weekly_data.groupby(["week", "hour_band"])
    .size()
    .reset_index(name="orders")
)

fig_week = px.line(
    weekly,
    x="week",
    y="orders",
    color="hour_band",
    markers=True,
    color_discrete_map={
        "Day": "#20D6A1",
        "Night": "#FF6685"
    },
    template="plotly_dark",
    title="Weekly Orders — Day vs Night"
)

fig_week.update_traces(line=dict(width=3), marker=dict(size=8))

fig_week.update_layout(
    height=420,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis_title="Week",
    yaxis_title="Number of Orders",
    hovermode="x unified"
)

st.plotly_chart(fig_week, use_container_width=True)

# =====================================================
# EXPERIMENT ANALYSIS
# Includes assigned users with zero night orders.
# =====================================================
st.markdown(
    '<div class="section-title">🧪 Free Delivery Experiment</div>',
    unsafe_allow_html=True
)

night_exp_orders = orders[
    orders["hour_band"] == "Night"
].merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

user_exp = (
    night_exp_orders.groupby(["customer_id", "experiment_group"])
    .agg(
        night_orders=("order_id", "count"),
        night_gmv=("gmv", "sum"),
        night_cm=("contribution_margin", "sum")
    )
    .reset_index()
)

user_exp = experiment[
    ["customer_id", "experiment_group"]
].merge(
    user_exp,
    on=["customer_id", "experiment_group"],
    how="left",
    validate="one_to_one"
)

for col in ["night_orders", "night_gmv", "night_cm"]:
    user_exp[col] = user_exp[col].fillna(0)

if group != "All":
    user_exp = user_exp[user_exp["experiment_group"] == group]

exp_summary = user_exp.groupby("experiment_group").agg(
    assigned_users=("customer_id", "count"),
    users_with_night_orders=(
        "night_orders", lambda x: (x > 0).sum()
    ),
    total_night_orders=("night_orders", "sum"),
    total_night_gmv=("night_gmv", "sum"),
    total_night_cm=("night_cm", "sum"),
    avg_orders_per_user=("night_orders", "mean")
).reset_index()

exp_summary["conversion_pct"] = (
    exp_summary["users_with_night_orders"]
    / exp_summary["assigned_users"] * 100
)

exp_summary["cm_per_order"] = (
    exp_summary["total_night_cm"]
    / exp_summary["total_night_orders"].replace(0, float("nan"))
)

st.dataframe(
    exp_summary.round(3),
    use_container_width=True,
    hide_index=True
)

if group == "All" and len(exp_summary) == 2:
    rates = exp_summary.set_index("experiment_group")[
        "avg_orders_per_user"
    ]
    control_rate = rates.get("control", 0)
    free_rate = rates.get("free_delivery", 0)

    lift = (
        (free_rate / control_rate - 1) * 100
        if control_rate > 0 else 0
    )

    st.markdown(
        f"""
        <div class="insight">
            <b>Experiment insight</b><br>
            Free delivery night-order lift:
            <span style="color:#20D6A1;font-size:25px;font-weight:800;">
                {lift:.2f}%
            </span><br>
            More orders, but check contribution margin before scaling.
        </div>
        """,
        unsafe_allow_html=True
    )

# =====================================================
# ORDER LEVEL DRILL DOWN
# =====================================================
st.markdown(
    '<div class="section-title">🔎 Order-Level Explorer</div>',
    unsafe_allow_html=True
)

show_cols = [
    "order_id",
    "customer_id",
    "city",
    "created_at_ist",
    "hour_band",
    "gmv",
    "discount",
    "contribution_margin"
]

st.caption(
    f"Showing up to 500 matching orders. "
    f"Total matching records: {len(filtered):,}"
)

st.dataframe(
    filtered[show_cols].head(500),
    use_container_width=True,
    hide_index=True
)

# =====================================================
# FOOTER
# =====================================================
st.markdown("""
<div style="
    text-align:center;
    color:#8294b9;
    padding:30px 0 10px 0;
    letter-spacing:2px;
">
    ZIPTO NIGHT OWL • DATA-DRIVEN DECISIONS • 2026
</div>
""", unsafe_allow_html=True)
