
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

st.set_page_config(
    page_title="URBAN PULSE",
    page_icon="🏙️",
    layout="wide"
)

@st.cache_resource
def get_engine():
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username="postgres",
        password="YOUR_PASSWORD",
        host="localhost",
        port=5432,
        database="urban_pulse_AI_and_mlDB"
    )
    return create_engine(connection_url)

@st.cache_data(ttl=300)
def load_data():
    engine = get_engine()

    with engine.connect() as connection:
        data = pd.read_sql_query(
            "SELECT * FROM public.nyc311_requests",
            connection
        )

    data["created_date"] = pd.to_datetime(
        data["created_date"],
        errors="coerce",
        utc=True
    )

    if "closed_date" in data.columns:
        data["closed_date"] = pd.to_datetime(
            data["closed_date"],
            errors="coerce",
            utc=True
        )

    if "resolution_hours" in data.columns:
        data["resolution_hours"] = pd.to_numeric(
            data["resolution_hours"],
            errors="coerce"
        )

    return data


try:
    df = load_data()
except Exception as error:
    st.error("Unable to connect to PostgreSQL or load the dataset.")
    st.exception(error)
    st.stop()


st.title("🏙️ URBAN PULSE")
st.subheader("Citizen Complaint Intelligence & Resolution Analytics")

st.sidebar.title("Dashboard Navigation")

pages = [
    "Overview Dashboard",
    "Complaint Analysis",
    "Borough Analysis",
    "Agency Analysis",
    "Resolution Analysis",
    "Priority Insights",
    "Data Explorer"
]

selected_page = st.sidebar.selectbox(
    "Select Dashboard Page",
    pages
)


st.sidebar.header("Filters")

filtered_df = df.copy()

if "created_date" in df.columns and df["created_date"].notna().any():

    min_date = df["created_date"].min().date()
    max_date = df["created_date"].max().date()

    selected_dates = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates

        filtered_df = filtered_df[
            (filtered_df["created_date"].dt.date >= start_date) &
            (filtered_df["created_date"].dt.date <= end_date)
        ]


if "borough" in df.columns:
    boroughs = sorted(
        df["borough"].dropna().unique().tolist()
    )

    selected_boroughs = st.sidebar.multiselect(
        "Select Borough",
        boroughs,
        default=boroughs
    )

    filtered_df = filtered_df[
        filtered_df["borough"].isin(selected_boroughs)
    ]


if "complaint_type" in df.columns:
    complaint_types = sorted(
        df["complaint_type"].dropna().unique().tolist()
    )

    selected_complaints = st.sidebar.multiselect(
        "Select Complaint Type",
        complaint_types
    )

    if selected_complaints:
        filtered_df = filtered_df[
            filtered_df["complaint_type"].isin(selected_complaints)
        ]


if "is_closed" in filtered_df.columns:
    closed_status = (
        filtered_df["is_closed"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "t", "yes"])
    )
else:
    closed_status = pd.Series(
        False,
        index=filtered_df.index
    )

total_complaints = len(filtered_df)
closed_complaints = int(closed_status.sum())
open_complaints = total_complaints - closed_complaints

closure_rate = (
    closed_complaints / total_complaints * 100
    if total_complaints > 0 else 0
)

if "resolution_hours" in filtered_df.columns:
    valid_resolution = filtered_df[
        filtered_df["resolution_hours"].notna() &
        (filtered_df["resolution_hours"] >= 0)
    ]

    median_resolution = (
        valid_resolution["resolution_hours"].median()
        if not valid_resolution.empty else 0
    )

    delayed_complaints = int(
        (valid_resolution["resolution_hours"] > 72).sum()
    )
else:
    valid_resolution = pd.DataFrame()
    median_resolution = 0
    delayed_complaints = 0


def show_kpis():
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Complaints",
        f"{total_complaints:,}"
    )

    col2.metric(
        "Open Complaints",
        f"{open_complaints:,}"
    )

    col3.metric(
        "Closed Complaints",
        f"{closed_complaints:,}"
    )

    col4.metric(
        "Closure Rate",
        f"{closure_rate:.2f}%"
    )

    col5, col6 = st.columns(2)

    col5.metric(
        "Median Resolution Hours",
        f"{median_resolution:.2f}"
    )

    col6.metric(
        "Complaints Over 72 Hours",
        f"{delayed_complaints:,}"
    )


def show_empty():
    st.warning("No records found for the selected filters.")


if filtered_df.empty:
    show_empty()
    st.stop()


if selected_page == "Overview Dashboard":

    st.header("Overview Dashboard")

    show_kpis()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top 10 Complaint Categories")

        complaint_data = (
            filtered_df["complaint_type"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        complaint_data.columns = [
            "Complaint Type",
            "Total Complaints"
        ]

        fig = px.bar(
            complaint_data,
            x="Total Complaints",
            y="Complaint Type",
            orientation="h",
            title="Top Complaint Categories"
        )

        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True, key="overview_complaints")

    with col2:
        st.subheader("Borough-wise Complaints")

        borough_data = (
            filtered_df["borough"]
            .value_counts()
            .reset_index()
        )

        borough_data.columns = [
            "Borough",
            "Total Complaints"
        ]

        fig = px.pie(
            borough_data,
            names="Borough",
            values="Total Complaints",
            title="Complaint Distribution by Borough"
        )

        st.plotly_chart(fig, use_container_width=True, key="overview_borough")

    st.subheader("Monthly Complaint Trends")

    monthly_data = filtered_df.dropna(
        subset=["created_date"]
    ).copy()

    monthly_data["Month"] = (
        monthly_data["created_date"]
        .dt.strftime("%Y-%m")
    )

    monthly_data = (
        monthly_data.groupby("Month")
        .size()
        .reset_index(name="Total Complaints")
        .sort_values("Month")
    )

    fig = px.line(
        monthly_data,
        x="Month",
        y="Total Complaints",
        markers=True,
        title="Monthly Complaint Trend"
    )

    st.plotly_chart(fig, use_container_width=True, key="overview_monthly")


elif selected_page == "Complaint Analysis":

    st.header("Complaint Analysis")

    complaint_data = (
        filtered_df["complaint_type"]
        .value_counts()
        .reset_index()
    )

    complaint_data.columns = [
        "Complaint Type",
        "Total Complaints"
    ]

    fig = px.bar(
        complaint_data.head(15),
        x="Complaint Type",
        y="Total Complaints",
        title="Top 15 Complaint Types"
    )

    st.plotly_chart(fig, use_container_width=True, key="complaint_top15")

    st.subheader("Complaint Category Details")

    st.dataframe(
        complaint_data,
        use_container_width=True,
        hide_index=True
    )


elif selected_page == "Borough Analysis":

    st.header("Borough Analysis")

    borough_data = (
        filtered_df.groupby("borough")
        .size()
        .reset_index(name="Total Complaints")
        .sort_values("Total Complaints", ascending=False)
    )

    fig = px.bar(
        borough_data,
        x="borough",
        y="Total Complaints",
        title="Total Complaints by Borough"
    )

    st.plotly_chart(fig, use_container_width=True, key="borough_volume")

    if not valid_resolution.empty:
        resolution_data = (
            valid_resolution.groupby("borough")["resolution_hours"]
            .median()
            .reset_index()
        )

        resolution_data.columns = [
            "Borough",
            "Median Resolution Hours"
        ]

        fig = px.bar(
            resolution_data,
            x="Borough",
            y="Median Resolution Hours",
            title="Median Resolution Time by Borough"
        )

        st.plotly_chart(fig, use_container_width=True, key="borough_resolution")

    st.dataframe(
        borough_data,
        use_container_width=True,
        hide_index=True
    )


elif selected_page == "Agency Analysis":

    st.header("Agency Analysis")

    agency_column = (
        "agency_name"
        if "agency_name" in filtered_df.columns
        else "agency"
    )

    if agency_column not in filtered_df.columns:
        st.warning("Agency column is not available.")
    else:
        agency_data = (
            filtered_df.groupby(agency_column)
            .size()
            .reset_index(name="Total Complaints")
            .sort_values("Total Complaints", ascending=False)
            .head(15)
        )

        fig = px.bar(
            agency_data,
            x=agency_column,
            y="Total Complaints",
            title="Agency Workload Distribution"
        )

        st.plotly_chart(fig, use_container_width=True, key="agency_workload")

        if not valid_resolution.empty:
            agency_resolution = (
                valid_resolution.groupby(agency_column)["resolution_hours"]
                .mean()
                .reset_index()
                .sort_values("resolution_hours", ascending=False)
            )

            fig = px.bar(
                agency_resolution,
                x=agency_column,
                y="resolution_hours",
                title="Average Resolution Time by Agency"
            )

            st.plotly_chart(fig, use_container_width=True, key="agency_resolution")

        st.dataframe(
            agency_data,
            use_container_width=True,
            hide_index=True
        )


elif selected_page == "Resolution Analysis":

    st.header("Resolution Analysis")

    if valid_resolution.empty:
        st.warning("Resolution time data is not available.")
    else:
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Resolution Hours",
            f"{valid_resolution['resolution_hours'].mean():.2f}"
        )

        col2.metric(
            "Median Resolution Hours",
            f"{valid_resolution['resolution_hours'].median():.2f}"
        )

        col3.metric(
            "Maximum Resolution Hours",
            f"{valid_resolution['resolution_hours'].max():.2f}"
        )

        fig = px.histogram(
            valid_resolution,
            x="resolution_hours",
            nbins=30,
            title="Resolution Time Distribution"
        )

        st.plotly_chart(fig, use_container_width=True, key="resolution_distribution")

        if "complaint_type" in valid_resolution.columns:
            complaint_resolution = (
                valid_resolution.groupby("complaint_type")["resolution_hours"]
                .median()
                .reset_index()
                .sort_values("resolution_hours", ascending=False)
                .head(15)
            )

            fig = px.bar(
                complaint_resolution,
                x="complaint_type",
                y="resolution_hours",
                title="Top 15 Complaint Types by Median Resolution Time"
            )

            st.plotly_chart(fig, use_container_width=True, key="resolution_complaint")


elif selected_page == "Priority Insights":

    st.header("Priority Insights")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Open Complaints",
        f"{open_complaints:,}"
    )

    col2.metric(
        "Complaints Over 72 Hours",
        f"{delayed_complaints:,}"
    )

    col3.metric(
        "Closure Rate",
        f"{closure_rate:.2f}%"
    )

    st.subheader("High-Priority Complaint Categories")

    if not valid_resolution.empty:
        priority_data = (
            valid_resolution.groupby("complaint_type")
            .agg(
                Total_Complaints=("complaint_type", "size"),
                Median_Resolution_Hours=("resolution_hours", "median")
            )
            .reset_index()
        )

        priority_data = priority_data[
            priority_data["Total_Complaints"] >= 100
        ].sort_values(
            ["Total_Complaints", "Median_Resolution_Hours"],
            ascending=False
        ).head(15)

        st.dataframe(
            priority_data,
            use_container_width=True,
            hide_index=True
        )

    if "borough" in filtered_df.columns:
        st.subheader("Open Complaints by Borough")

        open_data = filtered_df.loc[~closed_status]

        borough_open = (
            open_data["borough"]
            .value_counts()
            .reset_index()
        )

        borough_open.columns = [
            "Borough",
            "Open Complaints"
        ]

        fig = px.bar(
            borough_open,
            x="Borough",
            y="Open Complaints",
            title="Open Complaints by Borough"
        )

        st.plotly_chart(fig, use_container_width=True, key="priority_open_borough")


elif selected_page == "Data Explorer":

    st.header("Data Explorer")

    st.write(
        f"Total records available: {len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv_data,
        file_name="urban_pulse_filtered_data.csv",
        mime="text/csv"
    )


st.sidebar.divider()

st.sidebar.write("URBAN PULSE")
st.sidebar.caption("Citizen Complaint Intelligence & Resolution Analytics")
st.sidebar.caption("Data Source: NYC Open Data")
