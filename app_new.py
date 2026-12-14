
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Urban Pulse | NYC 311 Analytics",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# 2. CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: #e5e7eb;
}

[data-testid="stSidebar"] {
    background-color: #111c30;
    border-right: 1px solid #26364d;
}

h1, h2, h3 {
    color: #f1f5f9;
}

.metric-card {
    background: linear-gradient(135deg, #172b46, #142238);
    padding: 20px;
    border: 1px solid #29435f;
    border-radius: 14px;
    min-height: 125px;
}

.metric-label {
    color: #9fb4ca;
    font-size: 14px;
}

.metric-value {
    color: #ffffff;
    font-size: 27px;
    font-weight: 700;
    margin-top: 8px;
}

.metric-note {
    color: #34d399;
    font-size: 12px;
    margin-top: 5px;
}

.section-card {
    background-color: #142238;
    border: 1px solid #29435f;
    border-radius: 12px;
    padding: 16px;
}

div[data-testid="stMetric"] {
    background-color: #142238;
    border: 1px solid #29435f;
    padding: 15px;
    border-radius: 12px;
}

.stButton button {
    border-radius: 8px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# 3. HEADER
# --------------------------------------------------

st.markdown("""
# 🏙️ URBAN PULSE
### Citizen Complaint Intelligence & Resolution Analytics
""")

st.caption(
    "NYC 311 | Complaint monitoring | Service performance | Data intelligence"
)

st.divider()

# --------------------------------------------------
# 4. LOAD DATASET
# --------------------------------------------------

DATA_PATH = "data/processed/nyc311_cleaned.csv"


@st.cache_data
def load_data():

    df = pd.read_csv(DATA_PATH)

    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    if "created_date" in df.columns:
        df["created_date"] = pd.to_datetime(
            df["created_date"], errors="coerce"
        )

    if "closed_date" in df.columns:
        df["closed_date"] = pd.to_datetime(
            df["closed_date"], errors="coerce"
        )

    if "resolution_hours" in df.columns:
        df["resolution_hours"] = pd.to_numeric(
            df["resolution_hours"], errors="coerce"
        )

    elif (
        "created_date" in df.columns
        and "closed_date" in df.columns
    ):
        df["resolution_hours"] = (
            df["closed_date"] - df["created_date"]
        ).dt.total_seconds() / 3600

    if "is_closed" in df.columns:
        df["is_closed"] = (
            df["is_closed"].astype(str).str.lower()
            .isin(["true", "1", "yes", "closed"])
        )

    elif "closed_date" in df.columns:
        df["is_closed"] = df["closed_date"].notna()

    elif "status" in df.columns:
        df["is_closed"] = (
            df["status"].astype(str).str.lower()
            .isin(["closed", "resolved"])
        )

    else:
        df["is_closed"] = False

    return df


try:
    df = load_data()

except Exception as e:
    st.error("Unable to load the CSV dataset.")
    st.code(DATA_PATH)
    st.exception(e)
    st.stop()


# --------------------------------------------------
# 5. DATASET INFORMATION
# --------------------------------------------------

total_dataset_records = len(df)

st.sidebar.markdown("## 🏙️ Urban Pulse")
st.sidebar.caption("NYC 311 Analytics Platform")

st.sidebar.success(
    f"Dataset loaded: {total_dataset_records:,} records"
)

# --------------------------------------------------
# 6. FILTERS
# --------------------------------------------------

st.sidebar.divider()
st.sidebar.subheader("🎛️ Data Filters")

filtered_df = df.copy()

if "created_date" in df.columns:

    dates = df["created_date"].dropna()

    if not dates.empty:

        date_range = st.sidebar.date_input(
            "Complaint Date Range",
            value=(dates.min().date(), dates.max().date()),
            min_value=dates.min().date(),
            max_value=dates.max().date()
        )

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

            filtered_df = filtered_df[
                filtered_df["created_date"].dt.date.between(
                    date_range[0], date_range[1]
                )
            ]

if "borough" in df.columns:

    boroughs = sorted(
        df["borough"].dropna().astype(str).unique()
    )

    selected_boroughs = st.sidebar.multiselect(
        "Select Borough",
        boroughs,
        default=boroughs
    )

    filtered_df = filtered_df[
        filtered_df["borough"].astype(str).isin(selected_boroughs)
    ]

if "complaint_type" in df.columns:

    complaint_types = sorted(
        df["complaint_type"].dropna().astype(str).unique()
    )

    selected_complaints = st.sidebar.multiselect(
        "Select Complaint Type",
        complaint_types,
        default=complaint_types
    )

    filtered_df = filtered_df[
        filtered_df["complaint_type"].astype(str).isin(
            selected_complaints
        )
    ]

st.sidebar.divider()

if st.sidebar.button("🔄 Reset Filters", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

if filtered_df.empty:
    st.warning("No records match the selected filters. Please change your filters.")
    st.stop()

# --------------------------------------------------
# 7. KPI CALCULATIONS
# --------------------------------------------------

id_col = next(
    (
        col for col in ["unique_key", "complaint_id", "request_id"]
        if col in filtered_df.columns
    ),
    None
)

if id_col:
    total_requests = filtered_df[id_col].nunique()
else:
    total_requests = len(filtered_df)

closed_count = int(filtered_df["is_closed"].sum())

open_count = len(filtered_df) - closed_count

closure_rate = (
    closed_count / len(filtered_df) * 100
)

if "resolution_hours" in filtered_df.columns:

    valid_resolution = pd.to_numeric(
        filtered_df["resolution_hours"], errors="coerce"
    )

    valid_resolution = valid_resolution[
        valid_resolution >= 0
    ].dropna()

else:
    valid_resolution = pd.Series(dtype=float)

median_resolution = (
    valid_resolution.median()
    if not valid_resolution.empty else None
)

over_72_count = int((valid_resolution > 72).sum())

over_72_rate = (
    over_72_count / len(valid_resolution) * 100
    if not valid_resolution.empty else 0
)

# --------------------------------------------------
# 8. KPI DISPLAY
# --------------------------------------------------

st.subheader("📊 Performance Overview")

k1, k2, k3, k4, k5 = st.columns(5)

def show_kpi(column, label, value, note):

    column.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


show_kpi(
    k1, "TOTAL REQUESTS",
    f"{total_requests:,}", "Filtered complaints"
)

show_kpi(
    k2, "RECORDED CLOSURE",
    f"{closure_rate:.1f}%", "Closed records"
)

show_kpi(
    k3, "OPEN REQUESTS",
    f"{open_count:,}", "Awaiting recorded closure"
)

show_kpi(
    k4, "MEDIAN RESOLUTION",
    f"{median_resolution:.1f} hrs" if median_resolution is not None else "N/A",
    "Valid resolution durations"
)

show_kpi(
    k5, "OVER 72 HOURS",
    f"{over_72_rate:.1f}%", "Of valid resolution durations"
)

st.divider()

# --------------------------------------------------
# 9. NAVIGATION
# --------------------------------------------------

page = st.sidebar.radio(
    "📂 ANALYTICS PAGES",
    [
        "Overview Dashboard",
        "Complaint Analysis",
        "Borough Analysis",
        "Agency Analysis",
        "Resolution Analysis",
        "Priority Insights",
        "Data Explorer"
    ]
)

# --------------------------------------------------
# 10. OVERVIEW DASHBOARD
# --------------------------------------------------

if page == "Overview Dashboard":

    st.subheader("📈 City Complaint Overview")

    col1, col2 = st.columns(2)

    with col1:

        if "complaint_type" in filtered_df.columns:

            complaint_data = (
                filtered_df["complaint_type"]
                .value_counts()
                .head(10)
                .sort_values()
            )

            fig = px.bar(
                x=complaint_data.values,
                y=complaint_data.index,
                orientation="h",
                title="Top 10 Complaint Categories",
                labels={
                    "x": "Number of Requests",
                    "y": "Complaint Type"
                },
                template="plotly_dark"
            )

            fig.update_layout(
                plot_bgcolor="#142238",
                paper_bgcolor="#142238"
            )

            st.plotly_chart(fig, use_container_width=True)

    with col2:

        if "borough" in filtered_df.columns:

            borough_data = filtered_df["borough"].value_counts()

            fig = px.pie(
                names=borough_data.index,
                values=borough_data.values,
                hole=0.55,
                title="Complaint Distribution by Borough",
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="#142238"
            )

            st.plotly_chart(fig, use_container_width=True)

    # Complaint trend

    if "created_date" in filtered_df.columns:

        trend_data = (
            filtered_df.dropna(subset=["created_date"])
            .set_index("created_date")
            .resample("ME")
            .size()
            .reset_index(name="requests")
        )

        if not trend_data.empty:

            fig = px.line(
                trend_data,
                x="created_date",
                y="requests",
                markers=True,
                title="Monthly Complaint Trend",
                labels={
                    "created_date": "Month",
                    "requests": "Requests"
                },
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="#142238"
            )

            st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# 11. COMPLAINT ANALYSIS
# --------------------------------------------------

elif page == "Complaint Analysis":

    st.subheader("📋 Complaint Intelligence")

    if "complaint_type" in filtered_df.columns:

        complaint_data = (
            filtered_df["complaint_type"]
            .value_counts()
            .head(15)
            .reset_index()
        )

        complaint_data.columns = ["Complaint Type", "Requests"]

        fig = px.bar(
            complaint_data,
            x="Requests",
            y="Complaint Type",
            orientation="h",
            title="Top 15 Complaint Types",
            color="Requests",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            complaint_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Complaint type column not found.")

# --------------------------------------------------
# 12. BOROUGH ANALYSIS
# --------------------------------------------------

elif page == "Borough Analysis":

    st.subheader("🗺️ Borough Performance")

    if "borough" in filtered_df.columns:

        borough_data = (
            filtered_df.groupby("borough")
            .agg(
                Total_Requests=("borough", "size"),
                Closed_Requests=("is_closed", "sum")
            )
            .reset_index()
        )

        borough_data["Closure_Rate"] = (
            borough_data["Closed_Requests"]
            / borough_data["Total_Requests"] * 100
        )

        col1, col2 = st.columns(2)

        with col1:

            fig = px.bar(
                borough_data,
                x="borough",
                y="Total_Requests",
                title="Requests by Borough",
                color="Total_Requests",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = px.bar(
                borough_data,
                x="borough",
                y="Closure_Rate",
                title="Recorded Closure Rate by Borough",
                color="Closure_Rate",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            borough_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Borough column not found.")

# --------------------------------------------------
# 13. AGENCY ANALYSIS
# --------------------------------------------------

elif page == "Agency Analysis":

    st.subheader("🏢 Agency Performance")

    agency_col = next(
        (
            col for col in ["agency_name", "agency"]
            if col in filtered_df.columns
        ),
        None
    )

    if agency_col:

        agency_data = (
            filtered_df[agency_col]
            .value_counts()
            .head(15)
            .reset_index()
        )

        agency_data.columns = ["Agency", "Requests"]

        fig = px.bar(
            agency_data,
            x="Requests",
            y="Agency",
            orientation="h",
            color="Requests",
            title="Top 15 Complaint Handling Agencies",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            agency_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Agency column not found.")

# --------------------------------------------------
# 14. RESOLUTION ANALYSIS
# --------------------------------------------------

elif page == "Resolution Analysis":

    st.subheader("⏱️ Resolution Performance")

    if not valid_resolution.empty:

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                x=valid_resolution,
                nbins=35,
                title="Resolution Duration Distribution",
                labels={"x": "Resolution Hours"},
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = go.Figure(
                go.Box(
                    y=valid_resolution,
                    name="Resolution Hours",
                    boxpoints="outliers"
                )
            )

            fig.update_layout(
                title="Resolution Time Outliers",
                yaxis_title="Hours",
                template="plotly_dark",
                paper_bgcolor="#142238"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.write(
            "Valid resolution records:",
            f"{len(valid_resolution):,}"
        )

        st.write(
            "Average resolution:",
            f"{valid_resolution.mean():.2f} hours"
        )

        st.write(
            "Maximum resolution:",
            f"{valid_resolution.max():.2f} hours"
        )

    else:
        st.warning("No valid resolution duration records available.")

# --------------------------------------------------
# 15. PRIORITY INSIGHTS
# --------------------------------------------------

elif page == "Priority Insights":

    st.subheader("🚨 Priority Monitoring")

    if not valid_resolution.empty:

        delayed_df = filtered_df[
            pd.to_numeric(
                filtered_df["resolution_hours"],
                errors="coerce"
            ) > 72
        ].copy()

        col1, col2 = st.columns(2)

        col1.metric(
            "Delayed Requests",
            f"{len(delayed_df):,}"
        )

        col2.metric(
            "Delay Percentage",
            f"{over_72_rate:.2f}%"
        )

        st.markdown("### Requests taking more than 72 hours")

        st.dataframe(
            delayed_df.head(200),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Delayed Requests",
            delayed_df.to_csv(index=False).encode("utf-8"),
            "urban_pulse_delayed_requests.csv",
            "text/csv"
        )

    else:
        st.warning("No valid resolution duration records available.")

# --------------------------------------------------
# 16. DATA EXPLORER
# --------------------------------------------------

elif page == "Data Explorer":

    st.subheader("🔍 Dataset Explorer")

    search_text = st.text_input(
        "Search in complaint records"
    )

    display_df = filtered_df.copy()

    if search_text:

        text_columns = display_df.select_dtypes(
            include=["object", "string"]
        ).columns

        if len(text_columns) > 0:

            mask = display_df[text_columns].astype(str).apply(
                lambda col: col.str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            display_df = display_df[mask]

    st.write("Filtered dataset shape:", display_df.shape)

    st.dataframe(
        display_df.head(500),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Filtered Dataset",
        display_df.to_csv(index=False).encode("utf-8"),
        "urban_pulse_filtered_data.csv",
        "text/csv"
    )

# --------------------------------------------------
# 17. METHODOLOGY
# --------------------------------------------------

st.divider()

with st.expander("📘 KPI Definitions and Methodology"):

    st.markdown("""
    **Total Requests:** Distinct complaint identifiers in the filtered dataset.

    **Recorded Closure:** Percentage of filtered rows marked closed.

    **Open Requests:** Filtered rows without a recorded closure.

    **Median Resolution:** Median of valid, non-negative resolution durations in hours.

    **Over 72 Hours:** Percentage of valid resolution durations exceeding 72 hours.

    **Important:** Recorded closure does not measure citizen satisfaction.
    The 72-hour threshold is an illustrative project-defined analytical threshold,
    not an official NYC service-level standard.
    """)

# --------------------------------------------------
# 18. FOOTER
# --------------------------------------------------

st.divider()

st.markdown("""
<div style="text-align:center; color:#8da4bd; padding:15px;">
    <b>URBAN PULSE</b><br>
    Citizen Complaint Intelligence & Resolution Analytics<br>
    NYC 311 Data Analytics Project
</div>
""", unsafe_allow_html=True)
