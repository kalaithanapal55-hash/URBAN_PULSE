
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="URBAN PULSE",
    page_icon="🏙️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "data" / "processed" / "nyc311_final.csv"

st.title("🏙️ URBAN PULSE")
st.subheader("Citizen Complaint Intelligence & Resolution Analytics")

@st.cache_data
def load_data():

    data = pd.read_csv(CSV_PATH)

    date_columns = [
        "created_date",
        "closed_date",
        "due_date",
        "resolution_action_updated_date"
    ]

    for col in date_columns:
        if col in data.columns:
            data[col] = pd.to_datetime(
                data[col],
                errors="coerce",
                utc=True
            )

    if "is_closed" not in data.columns:
        data["is_closed"] = data["closed_date"].notna().astype(int)

    if "resolution_hours" not in data.columns:
        data["resolution_hours"] = (
            data["closed_date"] - data["created_date"]
        ).dt.total_seconds() / 3600

    data.loc[
        data["resolution_hours"] < 0,
        "resolution_hours"
    ] = None

    return data


st.write("CSV Path:", str(CSV_PATH))
st.write("CSV Exists:", CSV_PATH.exists())

if not CSV_PATH.exists():
    st.error("CSV file not found. Please check your folder structure.")
    st.stop()

try:
    df = load_data()
    st.success("Dataset loaded successfully!")
except Exception as e:
    st.error("Unable to load the dataset.")
    st.exception(e)
    st.stop()


st.sidebar.title("Dashboard Navigation")

page = st.sidebar.selectbox(
    "Select Dashboard",
    [
        "Overview",
        "Complaint Analysis",
        "Borough Analysis",
        "Agency Analysis",
        "Resolution Analysis",
        "Data Explorer"
    ]
)


st.sidebar.header("Filters")

filtered_df = df.copy()


if "borough" in filtered_df.columns:

    boroughs = sorted(
        filtered_df["borough"].dropna().unique().tolist()
    )

    selected_boroughs = st.sidebar.multiselect(
        "Select Borough",
        boroughs,
        default=boroughs
    )

    filtered_df = filtered_df[
        filtered_df["borough"].isin(selected_boroughs)
    ]


if "complaint_type" in filtered_df.columns:

    complaint_types = sorted(
        filtered_df["complaint_type"].dropna().unique().tolist()
    )

    selected_complaints = st.sidebar.multiselect(
        "Select Complaint Type",
        complaint_types,
        default=complaint_types
    )

    filtered_df = filtered_df[
        filtered_df["complaint_type"].isin(selected_complaints)
    ]


if "created_date" in filtered_df.columns:

    valid_dates = filtered_df["created_date"].dropna()

    if not valid_dates.empty:

        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        date_range = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

            start_date, end_date = date_range

            filtered_df = filtered_df[
                filtered_df["created_date"].dt.date.between(
                    start_date,
                    end_date
                )
            ]


total_requests = (
    filtered_df["unique_key"].nunique()
    if "unique_key" in filtered_df.columns
    else len(filtered_df)
)

closed_requests = filtered_df["is_closed"].eq(1).sum()

open_requests = len(filtered_df) - closed_requests

closure_rate = (
    closed_requests / len(filtered_df) * 100
    if len(filtered_df) > 0
    else 0
)

valid_resolution = filtered_df["resolution_hours"].dropna()

median_resolution = (
    valid_resolution.median()
    if not valid_resolution.empty
    else 0
)

over_72_hours = (
    (valid_resolution > 72).sum() / len(valid_resolution) * 100
    if len(valid_resolution) > 0
    else 0
)


def show_kpis():

    st.header("Five Key Performance Indicators")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Requests",
        f"{total_requests:,}"
    )

    col2.metric(
        "Recorded Closure Rate",
        f"{closure_rate:.2f}%"
    )

    col3.metric(
        "Open Requests",
        f"{open_requests:,}"
    )

    col4.metric(
        "Median Resolution",
        f"{median_resolution:.2f} Hours"
    )

    col5.metric(
        "Over 72 Hours",
        f"{over_72_hours:.2f}%"
    )


def show_chart(fig):

    st.plotly_chart(
        fig,
        use_container_width=True
    )


show_kpis()


if page == "Overview":

    st.header("Overview Dashboard")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top 10 Complaint Types")

        if "complaint_type" in filtered_df.columns:

            complaint_counts = (
                filtered_df["complaint_type"]
                .value_counts()
                .head(10)
                .reset_index()
            )

            complaint_counts.columns = [
                "Complaint Type",
                "Count"
            ]

            fig = px.bar(
                complaint_counts,
                x="Count",
                y="Complaint Type",
                orientation="h",
                title="Top 10 Complaints",
                template="plotly_dark"
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

            show_chart(fig)

    with col2:

        st.subheader("Borough-wise Complaints")

        if "borough" in filtered_df.columns:

            borough_counts = (
                filtered_df["borough"]
                .value_counts()
                .reset_index()
            )

            borough_counts.columns = [
                "Borough",
                "Count"
            ]

            fig = px.pie(
                borough_counts,
                names="Borough",
                values="Count",
                title="Complaints by Borough",
                template="plotly_dark"
            )

            show_chart(fig)

    st.subheader("Monthly Complaint Trend")

    if "created_date" in filtered_df.columns:

        monthly_data = filtered_df.dropna(
            subset=["created_date"]
        ).copy()

        monthly_data["Month"] = (
            monthly_data["created_date"].dt.strftime("%Y-%m")
        )

        monthly_counts = (
            monthly_data.groupby("Month")
            .size()
            .reset_index(name="Complaints")
        )

        fig = px.line(
            monthly_counts,
            x="Month",
            y="Complaints",
            markers=True,
            title="Monthly Complaint Trend",
            template="plotly_dark"
        )

        show_chart(fig)

    st.subheader("Latest Citizen Requests")

    display_columns = [
        col for col in [
            "unique_key",
            "created_date",
            "complaint_type",
            "borough",
            "status"
        ]
        if col in filtered_df.columns
    ]

    if display_columns:

        st.dataframe(
            filtered_df[display_columns].head(20),
            use_container_width=True
        )


elif page == "Complaint Analysis":

    st.header("Complaint Analysis")

    if "complaint_type" in filtered_df.columns:

        complaint_counts = (
            filtered_df["complaint_type"]
            .value_counts()
            .head(15)
            .reset_index()
        )

        complaint_counts.columns = [
            "Complaint Type",
            "Count"
        ]

        fig = px.bar(
            complaint_counts,
            x="Complaint Type",
            y="Count",
            title="Top 15 Complaint Types",
            template="plotly_dark"
        )

        show_chart(fig)

        st.subheader("Complaint Type Details")

        st.dataframe(
            complaint_counts,
            use_container_width=True
        )


elif page == "Borough Analysis":

    st.header("Borough Analysis")

    if "borough" in filtered_df.columns:

        borough_counts = (
            filtered_df["borough"]
            .value_counts()
            .reset_index()
        )

        borough_counts.columns = [
            "Borough",
            "Complaint Count"
        ]

        col1, col2 = st.columns(2)

        with col1:

            fig = px.bar(
                borough_counts,
                x="Borough",
                y="Complaint Count",
                title="Borough-wise Complaints",
                template="plotly_dark"
            )

            show_chart(fig)

        with col2:

            fig = px.pie(
                borough_counts,
                names="Borough",
                values="Complaint Count",
                title="Borough Complaint Distribution",
                template="plotly_dark"
            )

            show_chart(fig)

        st.dataframe(
            borough_counts,
            use_container_width=True
        )


elif page == "Agency Analysis":

    st.header("Agency Analysis")

    if "agency_name" in filtered_df.columns:

        agency_counts = (
            filtered_df["agency_name"]
            .value_counts()
            .head(15)
            .reset_index()
        )

        agency_counts.columns = [
            "Agency",
            "Complaint Count"
        ]

        fig = px.bar(
            agency_counts,
            x="Complaint Count",
            y="Agency",
            orientation="h",
            title="Top 15 Agencies",
            template="plotly_dark"
        )

        fig.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        show_chart(fig)

        st.dataframe(
            agency_counts,
            use_container_width=True
        )


elif page == "Resolution Analysis":

    st.header("Resolution Analysis")

    resolution_data = filtered_df[
        filtered_df["resolution_hours"].notna()
    ]

    if not resolution_data.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Resolution",
            f"{resolution_data['resolution_hours'].mean():.2f} Hours"
        )

        col2.metric(
            "Median Resolution",
            f"{resolution_data['resolution_hours'].median():.2f} Hours"
        )

        col3.metric(
            "Maximum Resolution",
            f"{resolution_data['resolution_hours'].max():.2f} Hours"
        )

        fig = px.histogram(
            resolution_data,
            x="resolution_hours",
            nbins=40,
            title="Resolution Time Distribution",
            template="plotly_dark"
        )

        show_chart(fig)

        fig = px.box(
            resolution_data,
            y="resolution_hours",
            title="Resolution Time Outliers",
            template="plotly_dark"
        )

        show_chart(fig)

    else:

        st.info("No valid resolution-time records are available.")


elif page == "Data Explorer":

    st.header("Data Explorer")

    search_text = st.text_input(
        "Search Dataset"
    )

    display_df = filtered_df.copy()

    if search_text:

        mask = display_df.astype(str).apply(
            lambda col: col.str.contains(
                search_text,
                case=False,
                na=False
            )
        ).any(axis=1)

        display_df = display_df[mask]

    st.write("Total Records:", len(display_df))

    st.dataframe(
        display_df,
        use_container_width=True
    )

    csv_data = display_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Dataset",
        data=csv_data,
        file_name="urban_pulse_filtered_data.csv",
        mime="text/csv"
    )


st.divider()

st.caption(
    "URBAN PULSE | NYC 311 Citizen Complaint Intelligence & Resolution Analytics"
)
