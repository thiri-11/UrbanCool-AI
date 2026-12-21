# UrbanCool-AI

AI-powered urban heat intelligence and equitable cooling decision support system for Yangon, Myanmar.

## 1. Project Overview

UrbanCool-AI integrates satellite remote sensing, geospatial big data analytics, machine learning, and decision support technologies to identify urban heat hotspots, assess heat vulnerability, and recommend equitable cooling interventions.

The system aims to support evidence-based urban planning and climate resilience in Yangon, Myanmar.

## 2. Project Objectives

- Identify urban heat hotspots using satellite imagery.
- Analyse environmental, population, and urban development factors.
- Predict land surface temperature using machine learning.
- Assess spatial heat risk and population vulnerability.
- Recommend and prioritize suitable urban cooling interventions.
- Visualize analytical results through an interactive dashboard.
- Evaluate local and cloud-based Apache Spark processing performance.

## 3. System Architecture

```text
Data Sources
    |
    v
Remote Sensing and Data Collection
    |
    v
Bronze Layer - Raw Data
    |
    v
Apache Spark + Apache Sedona
    |
    v
Silver Layer - Processed Data
    |
    v
Machine Learning and Heat Risk Analysis
    |
    v
Cooling Decision Engine
    |
    v
Gold Layer - Analytical Results
    |
    v
Neon PostgreSQL + PostGIS
    |
    v
Interactive Streamlit Dashboard
```

The project follows a cloud-oriented architecture with local development support.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Remote Sensing | Google Earth Engine, Rasterio |
| Satellite Imagery | Landsat 8 and Landsat 9 |
| Population Data | WorldPop |
| Land Cover Data | ESA WorldCover |
| Urban Infrastructure Data | OpenStreetMap |
| Object Storage | S3-compatible object storage |
| Big Data Processing | Apache Spark, Databricks |
| Spatial Processing | Apache Sedona |
| Geospatial Analysis | GeoPandas, Shapely |
| Database | Neon PostgreSQL + PostGIS |
| Machine Learning | Scikit-learn, XGBoost |
| Explainable AI | SHAP |
| Risk and Decision Engine | Pandas, NumPy |
| Dashboard | Streamlit, Plotly, Pydeck |
| Version Control | Git, GitHub |
| Development Environment | Visual Studio Code |

## 5. Data Lake Architecture

### Bronze Layer

Bucket: `urbancool-bronze`

Stores original and raw datasets, including satellite imagery, population data, land cover, administrative boundaries, and urban infrastructure data.

### Silver Layer

Bucket: `urbancool-silver`

Stores cleaned, transformed, and spatially integrated datasets, including:

- Land Surface Temperature (LST)
- Normalized Difference Vegetation Index (NDVI)
- Normalized Difference Built-up Index (NDBI)
- Modified Normalized Difference Water Index (MNDWI)
- Grid-based geospatial features

### Gold Layer

Bucket: `urbancool-gold`

Stores final analytical outputs, including:

- Machine learning predictions
- Heat risk scores
- Cooling recommendations
- Benchmark results

## 6. Team Responsibilities

| Member | Module | Responsibility |
|---|---|---|
| M1 | Infrastructure and Database | Cloud infrastructure, storage, database, shared utilities, and system integration |
| M2 | Remote Sensing | Satellite data collection, preprocessing, and environmental indices |
| M3 | Geospatial Big Data | Spark processing, spatial joins, grid generation, and feature engineering |
| M4 | Machine Learning | Temperature prediction, model evaluation, and explainable AI |
| M5 | Risk and Decision Engine | Heat risk assessment and cooling intervention recommendations |
| M6 | Dashboard | Interactive maps, visualization, and decision support interface |

## 7. Repository Structure

```text
UrbanCool-AI/
├── .github/
├── benchmarks/
├── configs/
├── contracts/
├── dashboard/
├── docs/
├── infrastructure/
│   ├── databricks/
│   └── neon/
│       └── migrations/
├── notebooks/
│   ├── benchmarks/
│   ├── geospatial/
│   ├── infrastructure/
│   ├── machine_learning/
│   └── risk_engine/
├── sample_data/
├── src/
│   ├── common/
│   ├── decision_engine/
│   ├── geospatial/
│   ├── machine_learning/
│   ├── remote_sensing/
│   └── risk_engine/
├── tests/
├── .env.example
├── .gitattributes
├── .gitignore
├── compose.yaml
└── README.md
```

## 8. Development Modes

### Local Mode

Used for individual module development, testing, and early system integration.

- Local Python environment
- Local Apache Spark
- Apache Sedona
- Sample datasets
- No mandatory cloud compute usage

### Cloud Mode

Used for cloud-based processing, system integration, and performance evaluation.

- Databricks Apache Spark
- S3-compatible object storage
- Neon PostgreSQL and PostGIS
- Integrated analytical datasets

Cloud services and connectivity must be configured and validated before cloud execution.

## 9. Getting Started

### Clone the Repository

```bash
git clone <repository-url>
cd UrbanCool-AI
```

### Create a Python Virtual Environment

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Update `.env` with the appropriate local or cloud configuration.

Never commit actual database credentials, access keys, tokens, or passwords to GitHub.

## 10. Git Branch Strategy

| Branch | Purpose |
|---|---|
| main | Stable project releases |
| develop | Team integration
