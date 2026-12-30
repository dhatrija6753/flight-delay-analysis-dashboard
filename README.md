
# Flight Delay Intelligence Dashboard

An end-to-end interactive data analytics and visualization dashboard designed to analyze U.S. domestic flight delays, identify operational patterns, evaluate delay causes, and uncover insights through statistical analysis and geographic visualization.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Google Cloud](https://img.shields.io/badge/Google_Cloud-4285F4?style=for-the-badge&logo=googlecloud&logoColor=white)
![Scikit Learn](https://img.shields.io/badge/Scikit_Learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

## Live Dashboard

[Explore the Interactive Flight Delay Dashboard](https://flight-delay-app-599119912086.us-central1.run.app/)

## Project Overview

Flight delays significantly impact airline operations, passenger satisfaction, airport resource allocation, and operational efficiency.

This project implements a comprehensive data analytics workflow, covering data ingestion, preprocessing, feature engineering, statistical analysis, dimensionality reduction, and interactive visualization.

The project combines exploratory data analysis with an interactive web-based dashboard to transform complex aviation data into meaningful and actionable insights.

## Project Objectives

- Analyze flight arrival and departure delay patterns.
- Identify seasonal and temporal trends in flight delays.
- Evaluate the contribution of different delay causes.
- Perform data cleaning and missing value treatment.
- Detect and handle statistical outliers.
- Apply data transformations and normality testing.
- Reduce dimensionality using Principal Component Analysis (PCA).
- Visualize geographic patterns in flight delays.
- Develop an interactive dashboard for aviation analytics.

## Key Highlights

| Metric | Result |
|---|---|
| Flight records analyzed in the project report | 100,000 |
| Interactive dashboard modules | 7 |
| Departure and arrival delay correlation | Approximately 0.95 |
| Flight distance and air time correlation | Approximately 0.98 |
| Variance explained by first two principal components | Approximately 85% |
| Deployment platform | Google Cloud Run |

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Dashboard Framework | Dash |
| Data Processing | Pandas, NumPy |
| Data Visualization | Plotly |
| Statistical Analysis | SciPy |
| Machine Learning | Scikit-learn |
| Geographic Analysis | Geopy |
| Frontend | HTML, CSS |
| Cloud Deployment | Google Cloud Run |
| Version Control | GitHub |

## Dataset

The project utilizes U.S. domestic flight data originating from the Bureau of Transportation Statistics (BTS).

The academic analysis was conducted using a sample of 100,000 flight records.

Key attributes include:

- Flight date
- Departure delay
- Arrival delay
- Flight distance
- Air time
- Taxi-in and taxi-out time
- Carrier-related delays
- Weather-related delays
- National Airspace System delays
- Security-related delays
- Late aircraft delays

The dataset is not included in this repository due to its size.

Data source: [Bureau of Transportation Statistics](https://www.transtats.bts.gov/)

The dashboard expects a prepared CSV dataset at:

`data/flights_sample_3m.csv`

## Data Processing and Analytics Workflow

```mermaid
flowchart TD
    A[Flight Dataset] --> B[Data Ingestion]
    B --> C[Data Cleaning and Validation]
    C --> D[Feature Engineering]
    D --> E[Outlier Detection]
    E --> F[Data Transformation]
    F --> G[Statistical Analysis]
    G --> H[Dimensionality Reduction]
    H --> I[Interactive Visualizations]
    I --> J[Dash Web Application]
    J --> K[Google Cloud Run]
```

## Dashboard Features

### 1. Data Loading

- Load and explore flight datasets.
- Preview categorical and numerical attributes.
- Inspect sample records and dataset structure.

### 2. Data Cleaning

- Identify missing values across multiple features.
- Apply categorical and numerical cleaning techniques.
- Perform missing value imputation.
- Compare data before and after cleaning.
- Reset cleaning operations interactively.

### 3. Data Transformation

- Apply statistical data transformations.
- Compare original and transformed distributions.
- Evaluate changes in data distribution.
- Reduce the influence of skewness.

### 4. Outlier Detection

- Interquartile Range (IQR) method.
- Z-score-based detection.
- Percentile-based detection.
- Interactive threshold configuration.
- Visual comparison of original and cleaned datasets.

### 5. Dimensionality Reduction

- Principal Component Analysis (PCA).
- Feature normalization and preprocessing.
- Explained variance analysis.
- PCA scatter plots, biplots, scree plots, and component loadings.

### 6. Normality Analysis

- Statistical normality testing.
- Histogram-based distribution analysis.
- Quantile-Quantile (Q-Q) plots.
- Log and Box-Cox transformation options.
- Descriptive statistical summaries.

### 7. Geographic Visualization

- Interactive geographic visualization of U.S. flight delays.
- Location-based delay analysis.
- Time-based map animations.
- Geographic and temporal exploration of aviation performance.

## Key Analytical Findings

### Seasonal Delay Patterns

Summer recorded the highest proportion of delayed flights at approximately 20%, while Fall recorded the lowest at approximately 14%.

### Delay Cause Analysis

| Delay Cause | Contribution |
|---|---:|
| Carrier-related delays | 37.9% |
| Late aircraft delays | 37.0% |
| National Airspace System delays | 18.8% |
| Weather-related delays | 6.1% |
| Security-related delays | 0.2% |

Carrier-related and late aircraft delays collectively accounted for approximately 75% of the delay contribution in the analyzed sample.

### Correlation Analysis

- Departure and arrival delays demonstrated a strong positive correlation of approximately 0.95.
- Flight distance and air time demonstrated a correlation of approximately 0.98.
- Flight distance alone showed a weak relationship with delay severity.

### Principal Component Analysis

The first two principal components captured approximately 85% of the total variance in the academic analysis.

Departure and arrival delays contributed strongly to the first component, while flight distance and air time dominated the second component.

### Temporal Analysis

Evening departures showed greater delay variability compared with early morning departures, highlighting the potential accumulation of operational disruptions throughout the day.

## Repository Structure

```text
flight-delay-analysis-dashboard/
│
├── assets/              # CSS and chart styling
├── components/          # Dashboard layouts and UI modules
├── utils/               # Data processing and analysis modules
├── app.py               # Main Dash application
├── config.py            # Dataset configuration
├── requirements.txt     # Python dependencies
├── .gitignore           # Excluded files
└── README.md            # Project documentation
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/dhatrija6753/flight-delay-analysis-dashboard.git
cd flight-delay-analysis-dashboard
```

Alternatively, download the repository as a ZIP file from GitHub.

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

For macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare the Dataset

Create a folder named `data` in the project directory.

Obtain and prepare the required flight dataset using the original data source.

Place the prepared CSV file at:

```text
data/flights_sample_3m.csv
```

### 5. Run the Application

```bash
python app.py
```

Open the dashboard using the local URL displayed in the terminal.

## Business Applications

This project demonstrates how aviation analytics can support:

- Airline operational performance monitoring.
- Flight scheduling and resource allocation.
- Airport congestion analysis.
- Seasonal demand and delay analysis.
- Operational risk identification.
- Data-driven transportation planning.

## Skills Demonstrated

- End-to-end data analytics workflows
- Data ingestion and preprocessing
- Data quality validation
- Feature engineering
- Exploratory data analysis
- Statistical modeling and analysis
- Outlier detection
- Principal Component Analysis
- Interactive dashboard development
- Geographic data visualization
- Modular Python application development
- Cloud application deployment

## Future Enhancements

- Automated flight data ingestion pipelines.
- Integration with real-time flight data APIs.
- Predictive modeling for flight delays.
- Airline-specific performance monitoring.
- Automated data quality checks.
- Database and cloud data warehouse integration.
- CI/CD pipelines for automated deployment.

## Academic Context

This project was developed as part of DATS 6401 - Visualization of Complex Data at George Washington University.

Program: Master of Science in Data Science

## Author

**Dhatrija Sukasi**

Master of Science in Data Science  
George Washington University

[GitHub Profile](https://github.com/dhatrija6753)
