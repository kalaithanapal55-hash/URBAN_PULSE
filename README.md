
# URBAN PULSE
## Citizen Complaint Intelligence & Resolution Analytics

### 1. Project Overview

Urban Pulse is a data analytics project that analyzes New York City 311 citizen complaints. It helps users understand complaint patterns, identify areas with high complaint volumes, analyze agency performance, and study complaint resolution times.

The project uses Python, Pandas, PostgreSQL, SQL, and Streamlit to process, store, analyze, and visualize complaint data through an interactive dashboard.

### 2. Problem Statement

City administrations receive thousands of complaints from citizens about services such as sanitation, noise, water, roads, and other public issues.

Analyzing these complaints manually is difficult because of the large volume of data.

Urban Pulse provides an interactive analytics solution to:
- Analyze citizen complaints.
- Identify common complaint types.
- Compare complaints across boroughs.
- Analyze agency performance.
- Monitor complaint resolution times.
- Identify open and delayed complaints.

### 3. Project Objectives

1. Collect NYC 311 complaint data.
2. Clean and preprocess the collected data.
3. Perform exploratory data analysis (EDA).
4. Store cleaned data in PostgreSQL.
5. Execute SQL queries for data analysis.
6. Build an interactive Streamlit dashboard.
7. Display important performance indicators.
8. Help users understand complaint and resolution patterns.

### 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Plotly | Interactive charts |
| Jupyter Notebook | Data analysis |
| PostgreSQL | Database storage |
| pgAdmin 4 | Database management |
| SQL | Data querying and analysis |
| Streamlit | Interactive dashboard |
| VS Code | Development environment |
| Git & GitHub | Version control and project hosting |

### 5. Dataset Information

**Dataset:** NYC 311 Service Requests

**Data source:** NYC Open Data

API endpoint:

https://data.cityofnewyork.us/resource/erm2-nwe9.json

The project collected approximately 100,000 records.

After cleaning, the dataset contained:

- Rows: 99,910
- Columns: 19

The dataset contains information about citizen complaints, including complaint descriptions, boroughs, agencies, creation dates, and closure details.

### 6. Project Workflow

The project follows these steps:

1. Data collection
2. Data loading
3. Data understanding
4. Data cleaning
5. Data preprocessing
6. Exploratory Data Analysis
7. Feature engineering
8. Data visualization
9. PostgreSQL database creation
10. Data insertion into PostgreSQL
11. SQL query analysis
12. Streamlit dashboard development
13. Dashboard testing
14. Project documentation

### 7. Data Cleaning and Preprocessing

The collected dataset was processed using Pandas.

Main activities:
- Removed unnecessary columns.
- Checked missing values.
- Handled missing data.
- Removed duplicate records where applicable.
- Converted date columns into datetime format.
- Standardized selected text columns.
- Created additional date and time features.
- Checked the final dataset structure.

The final cleaned dataset contained 99,910 rows and 19 columns.

### 8. Exploratory Data Analysis (EDA)

EDA was performed to understand complaint patterns.

Analysis included:

- Total complaint analysis.
- Borough-wise complaint analysis.
- Complaint-type analysis.
- Agency-wise complaint analysis.
- Monthly complaint analysis.
- Yearly complaint analysis.
- Daily complaint analysis.
- Hourly complaint analysis.
- Complaint status analysis.
- Resolution-time analysis.

### 9. Feature Engineering

Additional features were created from the complaint date and time.

Examples include:

- Created year
- Created month
- Created day
- Created hour
- Resolution hours
- Complaint status

These features help analyze when complaints are submitted and how long they take to resolve.

### 10. PostgreSQL Database Integration

PostgreSQL was used to store the cleaned NYC 311 dataset.

**Database name:** urban_pulse_AI_and_mlDB

**Table name:** public.nyc311_requests

The cleaned dataset was inserted into PostgreSQL using Python and database connectivity tools.

SQL was used to perform:
- Total record analysis.
- Missing-value analysis.
- Borough-wise analysis.
- Complaint-type analysis.
- Agency-wise analysis.
- Monthly and yearly analysis.
- Resolution-time analysis.
- Open and closed complaint analysis.

### 11. Streamlit Dashboard

An interactive dashboard was developed using Streamlit.

The dashboard allows users to filter and explore complaint information.

**Dashboard filters:**
- Date range
- Borough
- Complaint type

**Dashboard pages:**

1. Overview Dashboard
2. Complaint Analysis
3. Borough Analysis
4. Agency Analysis
5. Resolution Analysis
6. Priority Insights
7. Data Explorer

### 12. Five Main Dashboard KPIs

**1. Total Requests**

Displays the number of distinct complaint request identifiers in the filtered data.

**2. Recorded Closure**

Displays the percentage of filtered records marked as closed.

**3. Open Requests**

Displays the number of filtered records that are not marked as closed.

**4. Median Resolution Hours**

Displays the median time taken to resolve complaints.

**5. Over 72 Hours**

Displays the number of complaints with a resolution time greater than 72 hours.

### 13. Dashboard Features

- Interactive filters.
- Multiple analytical pages.
- Interactive charts and graphs.
- Borough comparison.
- Agency performance analysis.
- Complaint resolution analysis.
- Priority insights.
- Filtered data preview.
- Empty-state handling.
- Database connection error handling.

### 14. Expected Project Outcomes

The project provides an interactive way to explore NYC 311 complaint data.

It helps users:
- Understand complaint distribution.
- Identify frequently reported issues.
- Compare boroughs.
- Study agency performance.
- Understand complaint resolution patterns.
- Identify complaints that remain open or take longer to resolve.

### 15. Project Folder Structure

```text
URBAN_PULSE/
│
├── data/
│   ├── raw/
│   └── processed/
│       └── nyc311_final.csv
│
├── notebooks/
│   └── urban_pluse.ipynb
│
├── str_app.py
│
├── requirements.txt
│
├── README.md
│
└── .gitignore
```

### 16. Conclusion

Urban Pulse demonstrates how data analytics can be used to understand citizen complaints and public service performance.

The project combines Python-based data processing, exploratory data analysis, PostgreSQL database management, SQL queries, and Streamlit dashboard development.

It provides a practical analytics solution for exploring complaint patterns and understanding resolution performance.

### 17. Future Enhancements

- Add machine learning models to predict complaint resolution time.
- Develop complaint priority prediction.
- Add automated data updates.
- Introduce advanced agency performance indicators.
- Deploy the dashboard online.
- Add real-time complaint monitoring.

### 18. Skills Demonstrated

- Python programming
- Data cleaning
- Data preprocessing
- Exploratory data analysis
- Data visualization
- SQL
- PostgreSQL
- Database connectivity
- Streamlit application development
- Dashboard development
- Git and GitHub
- Analytical problem-solving

**Project Title:** URBAN PULSE – Citizen Complaint Intelligence & Resolution Analytics

**Project Type:** Data Analytics and Interactive Dashboard

**Domain:** Public Services and Government Data Analytics


### 19. Running the Dashboard Locally

The Urban Pulse dashboard is developed using Streamlit and can be executed locally through Visual Studio Code (VS Code).

**Steps to run the dashboard:**

1. Open the Urban Pulse project folder in VS Code.
2. Open the integrated terminal.
3. Activate the Python virtual environment.
4. Install the required libraries using `requirements.txt`.
5. Execute the following command:

```bash
streamlit run app.py
```

**Local Dashboard URL:**

https://urban-pulse-dashboard.streamlit.app/

The dashboard opens in a web browser and allows users to interact with complaint analytics, apply filters, view charts, and explore NYC 311 records.

**Note:** The local URL works only when the Streamlit application is running on the user's computer. It is not a public deployment link.
