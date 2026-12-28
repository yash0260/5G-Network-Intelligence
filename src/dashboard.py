import pandas as pd
import plotly.express as px
import streamlit as st


DATA_PATH = "results/root_cause_analysis.csv"


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="5G Network Intelligence",
    page_icon="📡",
    layout="wide",
)


# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH)

    data["timestamp"] = pd.to_datetime(
        data["timestamp"]
    )

    return data


data = load_data()


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------

st.title("📡 5G Network Intelligence")

st.caption(
    "5G network monitoring, anomaly detection and explainable "
    "root-cause analysis for a simulated radio network."
)


# ---------------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------------

st.sidebar.header("Network Filters")


available_cells = sorted(
    data["cell_id"].unique()
)


selected_cells = st.sidebar.multiselect(
    "Select cells",
    available_cells,
    default=available_cells,
)


status_options = [
    "normal",
    "anomaly",
]


selected_status = st.sidebar.multiselect(
    "Network status",
    status_options,
    default=status_options,
)


filtered_data = data[
    data["cell_id"].isin(selected_cells)
    & data["predicted_status"].isin(selected_status)
].copy()


# ---------------------------------------------------------
# TOP KPI CARDS
# ---------------------------------------------------------

total_measurements = len(filtered_data)


total_anomalies = len(
    filtered_data[
        filtered_data["predicted_status"] == "anomaly"
    ]
)


unknown_anomalies = len(
    filtered_data[
        filtered_data["predicted_root_cause"] == "unknown"
    ]
)


anomaly_rate = (
    total_anomalies / total_measurements * 100
    if total_measurements > 0
    else 0
)


average_latency = (
    filtered_data["latency_ms"].mean()
    if total_measurements > 0
    else 0
)


col1, col2, col3, col4, col5 = st.columns(5)


col1.metric(
    "Measurements",
    f"{total_measurements:,}",
)


col2.metric(
    "Detected Anomalies",
    f"{total_anomalies:,}",
)


col3.metric(
    "Unknown Anomalies",
    f"{unknown_anomalies:,}",
)


col4.metric(
    "Anomaly Rate",
    f"{anomaly_rate:.1f}%",
)


col5.metric(
    "Average Latency",
    f"{average_latency:.1f} ms",
)


st.divider()


# ---------------------------------------------------------
# NETWORK HEALTH
# ---------------------------------------------------------

st.subheader("Network Health Overview")


if anomaly_rate < 10:

    st.success(
        "🟢 Network status: HEALTHY"
    )

elif anomaly_rate < 25:

    st.warning(
        "🟠 Network status: DEGRADED"
    )

else:

    st.error(
        "🔴 Network status: HIGH INCIDENT RATE"
    )


health_col1, health_col2 = st.columns(2)


# ---------------------------------------------------------
# NORMAL VS ANOMALY CHART
# ---------------------------------------------------------

with health_col1:

    status_counts = (
        filtered_data[
            "predicted_status"
        ]
        .value_counts()
        .reset_index()
    )


    status_counts.columns = [
        "Status",
        "Count",
    ]


    status_chart = px.pie(
        status_counts,
        names="Status",
        values="Count",
        title="Normal vs Anomalous Measurements",
        hole=0.45,
    )


    st.plotly_chart(
        status_chart,
        width="stretch",
    )


# ---------------------------------------------------------
# ROOT CAUSE CHART
# ---------------------------------------------------------

with health_col2:

    root_cause_data = filtered_data[
        filtered_data[
            "predicted_root_cause"
        ].isin(
            [
                "congestion",
                "interference",
                "backhaul_degradation",
                "unknown",
            ]
        )
    ]


    cause_counts = (
        root_cause_data[
            "predicted_root_cause"
        ]
        .value_counts()
        .reset_index()
    )


    cause_counts.columns = [
        "Root Cause",
        "Count",
    ]


    cause_chart = px.bar(
        cause_counts,
        x="Root Cause",
        y="Count",
        title="Detected Incident Root Causes",
    )


    st.plotly_chart(
        cause_chart,
        width="stretch",
    )


# ---------------------------------------------------------
# KPI TIME SERIES
# ---------------------------------------------------------

st.divider()

st.subheader("Network KPI Trends")


selected_cell = st.selectbox(
    "Cell to inspect",
    available_cells,
)


cell_data = data[
    data["cell_id"] == selected_cell
].sort_values(
    "timestamp"
)


metric_choice = st.selectbox(
    "KPI",
    [
        "latency_ms",
        "throughput_mbps",
        "packet_loss_pct",
        "sinr_db",
        "rsrq_db",
        "rsrp_dbm",
        "prb_utilization_pct",
        "active_ues",
    ],
)


kpi_chart = px.line(
    cell_data,
    x="timestamp",
    y=metric_choice,
    color="predicted_status",
    title=(
        f"{selected_cell} — "
        f"{metric_choice}"
    ),
)


st.plotly_chart(
    kpi_chart,
    width="stretch",
)


# ---------------------------------------------------------
# CELL RISK RANKING
# ---------------------------------------------------------

st.divider()

st.subheader("📶 Cell Risk Ranking")


cell_risk = (
    data.groupby("cell_id")
    .agg(
        total_measurements=(
            "cell_id",
            "count",
        ),
        detected_anomalies=(
            "predicted_status",
            lambda values: (values == "anomaly").sum(),
        ),
        avg_latency_ms=(
            "latency_ms",
            "mean",
        ),
        avg_packet_loss_pct=(
            "packet_loss_pct",
            "mean",
        ),
    )
    .reset_index()
)


cell_risk["anomaly_rate_pct"] = (
    cell_risk["detected_anomalies"]
    / cell_risk["total_measurements"]
    * 100
)


def assign_risk_level(rate):

    if rate >= 25:
        return "HIGH"

    elif rate >= 15:
        return "MEDIUM"

    else:
        return "LOW"


cell_risk["risk_level"] = (
    cell_risk["anomaly_rate_pct"].apply(
        assign_risk_level
    )
)


cell_risk = cell_risk.sort_values(
    "anomaly_rate_pct",
    ascending=False,
)


cell_risk["anomaly_rate_pct"] = (
    cell_risk["anomaly_rate_pct"].round(2)
)


cell_risk["avg_latency_ms"] = (
    cell_risk["avg_latency_ms"].round(2)
)


cell_risk["avg_packet_loss_pct"] = (
    cell_risk["avg_packet_loss_pct"].round(2)
)


risk_chart = px.bar(
    cell_risk,
    x="cell_id",
    y="anomaly_rate_pct",
    color="risk_level",
    title="Anomaly Rate by 5G Cell",
    labels={
        "cell_id": "Cell",
        "anomaly_rate_pct": "Anomaly Rate (%)",
        "risk_level": "Risk Level",
    },
)


st.plotly_chart(
    risk_chart,
    width="stretch",
)


st.dataframe(
    cell_risk[
        [
            "cell_id",
            "risk_level",
            "detected_anomalies",
            "anomaly_rate_pct",
            "avg_latency_ms",
            "avg_packet_loss_pct",
        ]
    ],
    width="stretch",
)


# ---------------------------------------------------------
# CELL PERFORMANCE
# ---------------------------------------------------------

st.divider()

st.subheader("Cell Performance")


cell_summary = (
    filtered_data
    .groupby("cell_id")
    .agg(
        measurements=(
            "cell_id",
            "count",
        ),
        avg_latency_ms=(
            "latency_ms",
            "mean",
        ),
        avg_throughput_mbps=(
            "throughput_mbps",
            "mean",
        ),
        avg_packet_loss_pct=(
            "packet_loss_pct",
            "mean",
        ),
        avg_sinr_db=(
            "sinr_db",
            "mean",
        ),
        avg_prb_utilization=(
            "prb_utilization_pct",
            "mean",
        ),
    )
    .round(2)
    .reset_index()
)


st.dataframe(
    cell_summary,
    width="stretch",
)


# ---------------------------------------------------------
# INCIDENT EXPLORER
# ---------------------------------------------------------

st.divider()

st.subheader("🚨 Incident Explorer")


incidents = filtered_data[
    filtered_data[
        "predicted_status"
    ] == "anomaly"
].copy()


if incidents.empty:

    st.info(
        "No incidents match the selected filters."
    )

else:

    display_columns = [
        "timestamp",
        "cell_id",
        "predicted_root_cause",
        "diagnostic_score",
        "latency_ms",
        "throughput_mbps",
        "packet_loss_pct",
        "sinr_db",
        "prb_utilization_pct",
    ]


    st.dataframe(
        incidents[
            display_columns
        ].sort_values(
            "timestamp",
            ascending=False,
        ),
        width="stretch",
    )


# ---------------------------------------------------------
# INCIDENT INVESTIGATION
# ---------------------------------------------------------

st.divider()

st.subheader("Incident Investigation")


if not incidents.empty:

    incident_options = incidents.apply(
        lambda row:
        (
            f"{row['timestamp']} | "
            f"{row['cell_id']} | "
            f"{row['predicted_root_cause']}"
        ),
        axis=1,
    ).tolist()


    selected_incident = st.selectbox(
        "Select an incident",
        incident_options,
    )


    selected_index = incident_options.index(
        selected_incident
    )


    incident = incidents.iloc[
        selected_index
    ]


    if (
        incident[
            "predicted_root_cause"
        ]
        == "unknown"
    ):

        st.warning(
            "⚠️ Anomaly detected, but the system "
            "cannot assign a reliable root cause."
        )

    else:

        st.error(
            f"Detected root cause: "
            f"{incident['predicted_root_cause']}"
        )


    i1, i2, i3, i4, i5 = st.columns(5)


    i1.metric(
        "Latency",
        f"{incident['latency_ms']:.1f} ms",
    )


    i2.metric(
        "Throughput",
        f"{incident['throughput_mbps']:.1f} Mbps",
    )


    i3.metric(
        "Packet Loss",
        f"{incident['packet_loss_pct']:.1f}%",
    )


    i4.metric(
        "SINR",
        f"{incident['sinr_db']:.1f} dB",
    )


    i5.metric(
        "Diagnostic Score",
        f"{incident['diagnostic_score']}",
    )


    st.markdown(
        "### Diagnostic Evidence"
    )


    st.write(
        incident[
            "diagnostic_evidence"
        ]
    )


# ---------------------------------------------------------
# RAW DATA
# ---------------------------------------------------------

st.divider()


with st.expander(
    "View raw network telemetry"
):

    st.dataframe(
        filtered_data,
        width="stretch",
    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.caption(
    "5G Network Intelligence — "
    "Isolation Forest anomaly detection + "
    "telecom-specific explainable root-cause analysis."
)