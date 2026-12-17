# 🎮 Video Games Analytics

### End-to-End Data Engineering & Data Analytics Project

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458?logo=pandas&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-Analytics-4479A1)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-11557C)
![Seaborn](https://img.shields.io/badge/Seaborn-Statistical%20Visualization-4C72B0)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)

---

## 📌 Project Overview

**Video Games Analytics** is an end-to-end Data Engineering and Data Analytics project designed to explore historical video game sales across different platforms, genres, publishers, years, and geographical regions.

The project demonstrates how to build a complete data pipeline using **Python, Pandas, PostgreSQL, SQL, Matplotlib, and Seaborn**.

It covers the entire data lifecycle:

1. Data extraction
2. Data exploration and validation
3. Data cleaning and transformation
4. PostgreSQL database integration
5. SQL analytics
6. Python data analysis
7. Data visualization
8. Reporting and documentation

The objective is to transform raw video game sales data into structured, reliable, and actionable analytical insights.

> **Important:** The dataset contains historical sales estimates. Results describe the available dataset and should not be interpreted as complete or current global video game market statistics.

---

## 🎯 Project Objectives

The main objectives are to:

- Build a reproducible ETL pipeline using Python.
- Explore and clean historical video game sales data.
- Store structured datasets in PostgreSQL.
- Perform advanced SQL analysis.
- Identify the best-selling video games.
- Compare gaming platforms by worldwide sales.
- Analyze sales performance across video game genres.
- Identify leading video game publishers.
- Compare regional sales distributions.
- Explore historical sales trends.
- Create professional analytical dashboards.
- Demonstrate practical Data Engineering and Data Analytics skills.

---

## 📂 Dataset Information

### Data Source

**Dataset:** Video Game Sales (VG Sales)

**Platform:** Kaggle

**Dataset author:** gregorut

**Underlying sales source:** VGChartz

🔗 [Download Video Game Sales Dataset on Kaggle](https://www.kaggle.com/datasets/gregorut/videogamesales)

### Original Dataset

The original dataset contains:

| Metric | Value |
|---|---:|
| Total records | 16,598 |
| Total columns | 11 |
| Earliest release year | 1980 |
| Latest release year | 2020 |
| Missing release years | 271 |
| Missing publishers | 58 |
| Complete duplicate records | 0 |

### Dataset Columns

| Column | Description |
|---|---|
| Rank | Original sales ranking |
| Name | Video game title |
| Platform | Gaming platform |
| Year | Release year |
| Genre | Video game genre |
| Publisher | Publishing company |
| NA_Sales | North American sales |
| EU_Sales | European sales |
| JP_Sales | Japanese sales |
| Other_Sales | Sales in other regions |
| Global_Sales | Worldwide sales |

**Sales values are expressed in millions of units sold, not monetary revenue.**

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data pipeline development |
| Pandas | Data manipulation and cleaning |
| NumPy | Numerical processing |
| PostgreSQL | Relational database |
| SQL | Data analysis and aggregation |
| psycopg | PostgreSQL connectivity |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Git | Version control |
| GitHub | Project documentation and publication |

---

## 🏗️ Project Architecture

The project follows a modular ETL and analytics architecture.

```text
Raw Dataset
     |
     v
Data Extraction
src/extract.py
     |
     v
Data Cleaning & Transformation
src/transform.py
     |
     v
Cleaned CSV Dataset
data/processed/vgsales_clean.csv
     |
     v
PostgreSQL Database
src/load.py
     |
     v
SQL Analytics
sql/queries.sql
     |
     v
Python Analysis
src/analysis.py
     |
     v
Analysis CSV Files
data/processed/analysis/
     |
     v
Data Visualization
src/visualization.py
     |
     v
PNG Dashboards
dashboard/
```

This architecture separates extraction, transformation, loading, analysis, and visualization into independent modules.

---

## 📁 Project Structure

```text
video-games-analytics/
│
├── data/
│   ├── raw/
│   │   └── vgsales.csv
│   │
│   └── processed/
│       ├── vgsales_clean.csv
│       │
│       └── analysis/
│           ├── 01_top_10_games.csv
│           ├── 02_top_10_platforms.csv
│           ├── 03_sales_by_genre.csv
│           ├── 04_sales_by_region.csv
│           ├── 05_top_15_publishers.csv
│           ├── 06_annual_sales.csv
│           ├── 07_top_genres_by_region.csv
│           ├── 08_top_platforms_by_region.csv
│           ├── 09_average_sales_by_genre.csv
│           ├── 10_top_games_by_decade.csv
│           ├── 11_regional_market_share.csv
│           └── 12_global_kpis.csv
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   ├── analysis.py
│   └── visualization.py
│
├── sql/
│   ├── schema.sql
│   └── queries.sql
│
├── dashboard/
│   ├── 01_video_games_kpi_dashboard.png
│   ├── 02_top_10_best_selling_games.png
│   ├── 03_top_10_gaming_platforms.png
│   ├── 04_global_sales_by_genre.png
│   ├── 05_regional_video_game_sales.png
│   ├── 06_top_15_video_game_publishers.png
│   ├── 07_video_game_sales_over_time.png
│   ├── 08_top_genres_by_region.png
│   ├── 09_top_platforms_by_region.png
│   └── 10_average_vs_median_sales_by_genre.png
│
├── notebooks/
├── tests/
├── docs/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

# 🔄 ETL Pipeline

## 1️⃣ Extract: Data Extraction

**Script:** `src/extract.py`

The extraction module reads the original dataset from:

```text
data/raw/vgsales.csv
```

### Extraction Operations

- Validate the dataset path.
- Load CSV data using Pandas.
- Validate the expected columns.
- Inspect data types.
- Identify missing values.
- Detect complete duplicate records.
- Generate descriptive statistics.
- Produce an extraction report.

### Extraction Results

| Metric | Result |
|---|---:|
| Extracted records | 16,598 |
| Extracted columns | 11 |
| Missing years | 271 |
| Missing publishers | 58 |
| Complete duplicates | 0 |

**Status: Successfully executed and validated.**

---

## 2️⃣ Transform: Data Cleaning

**Script:** `src/transform.py`

The transformation module prepares the raw dataset for database integration.

### Transformation Operations

**Text normalization**

- Remove unnecessary whitespace.
- Normalize text fields.
- Preserve meaningful category values.

**Missing value handling**

- Replace missing publishers with `Unknown`.
- Preserve missing release years.
- Convert `Year` to nullable integer format.

**Data validation**

- Validate numerical columns.
- Detect negative sales values.
- Check global sales against regional sales.
- Validate required fields.

**Duplicate management**

One confirmed duplicate of:

```text
Wii de Asobu: Metroid Prime
```

was removed.

Two conflicting records for:

```text
Madden NFL 13
Platform: PS3
Year: 2012
```

were preserved because their sales values differ.

These records remain documented for future investigation.

### Transformation Results

| Metric | Before | After |
|---|---:|---:|
| Total records | 16,598 | 16,597 |
| Missing years | 271 | 270 |
| Missing publishers | 58 | 0 |
| Complete duplicates | 0 | 0 |
| Confirmed duplicate records removed | 0 | 1 |

### Publisher Data Quality

After transformation, 261 records contain the publisher label `Unknown`.

This total consists of:

- 58 originally missing publisher values.
- 203 records already labeled `Unknown`.

Therefore:

```text
58 + 203 = 261
```

### Cleaned Dataset

The transformed dataset is exported to:

```text
data/processed/vgsales_clean.csv
```

**Final cleaned records: 16,597**

---

## 3️⃣ Load: PostgreSQL Integration

**Script:** `src/load.py`

**Database:** `video_games_analytics`

**Table:** `public.video_game_sales`

The loading module transfers cleaned data into PostgreSQL.

### Loading Features

- PostgreSQL connection management.
- CSV schema validation.
- Data type conversion.
- Batch insertion.
- Transaction management.
- Primary key conflict handling.
- Database record verification.
- Loading performance reporting.

The database schema is defined in:

```text
sql/schema.sql
```

### Database Design

The table contains 11 columns.

Important PostgreSQL types include:

```sql
rank INTEGER PRIMARY KEY,
name TEXT NOT NULL,
platform VARCHAR(30) NOT NULL,
release_year INTEGER,
genre VARCHAR(100) NOT NULL,
publisher TEXT NOT NULL,
global_sales NUMERIC(10,2) NOT NULL
```

The database also contains indexes on:

- Platform
- Release year
- Genre
- Publisher

### Loading Strategy

The pipeline uses:

```sql
ON CONFLICT (rank)
DO UPDATE
```

This allows existing records to be updated when the loading process is executed again.

The strategy prevents duplicate primary keys but does not automatically delete records removed from later source files.

### PostgreSQL Loading Results

| Metric | Result |
|---|---:|
| Source records | 16,597 |
| Processed records | 16,597 |
| Database records | 16,597 |
| Missing source records | 0 |
| Duplicate primary keys | 0 |
| Missing release years | 270 |
| Unknown publishers | 261 |
| Loading execution time | 0.63 seconds |

**Status: PostgreSQL loading successfully completed.**

---

# 📊 SQL Data Analysis

**File:** `sql/queries.sql`

The project includes **12 SQL analyses**.

The analyses use:

- `SELECT`
- `GROUP BY`
- `ORDER BY`
- `SUM()`
- `AVG()`
- `COUNT()`
- `FILTER`
- Common Table Expressions (CTEs)
- Window functions
- `ROW_NUMBER()`
- `PARTITION BY`
- `PERCENTILE_CONT()`

## SQL Analysis Overview

| # | Analysis |
|---|---|
| 01 | Top 10 Best-Selling Video Games |
| 02 | Top 10 Gaming Platforms |
| 03 | Global Sales by Genre |
| 04 | Regional Video Game Sales |
| 05 | Top 15 Video Game Publishers |
| 06 | Annual Video Game Sales |
| 07 | Top Genres by Region |
| 08 | Top Platforms by Region |
| 09 | Average and Median Sales by Genre |
| 10 | Best-Selling Games by Decade |
| 11 | Regional Sales Distribution |
| 12 | Global Dataset KPIs |

All 12 SQL analyses were successfully executed against PostgreSQL.

---

# 🔍 Key Analytical Findings

## 🎮 1. Best-Selling Video Games

| Rank | Game | Platform | Global Sales |
|---|---|---|---:|
| 1 | Wii Sports | Wii | 82.74M |
| 2 | Super Mario Bros. | NES | 40.24M |
| 3 | Mario Kart Wii | Wii | 35.82M |
| 4 | Wii Sports Resort | Wii | 33.00M |
| 5 | Pokémon Red/Pokémon Blue | GB | 31.37M |

### Insight

Nintendo dominates the highest-selling game records in this dataset.

Wii Sports leads with approximately **82.74 million units sold**.

---

## 🕹️ 2. Best-Selling Gaming Platforms

| Platform | Global Sales |
|---|---:|
| PS2 | 1,255.64M |
| Xbox 360 | 979.96M |
| PS3 | 957.84M |
| Wii | 926.69M |
| Nintendo DS | 822.49M |

### Insight

PlayStation 2 leads the platform ranking with approximately **1.26 billion units** in cumulative game sales.

These figures represent sales of games associated with each platform, not console hardware sales.

---

## 🎯 3. Global Sales by Genre

| Genre | Global Sales |
|---|---:|
| Action | 1,751.18M |
| Sports | 1,330.93M |
| Shooter | 1,037.35M |
| Role-Playing | 927.37M |
| Platform | 831.37M |

### Insight

Action is the leading genre by cumulative worldwide sales.

However, Platform games achieve the highest average sales per game record.

---

## 🌍 4. Regional Sales Distribution

| Region | Sales | Share |
|---|---:|---:|
| North America | 4,392.95M | 49.27% |
| Europe | 2,434.13M | 27.30% |
| Japan | 1,291.00M | 14.48% |
| Other Regions | 797.75M | 8.95% |

### Insight

North America represents nearly half of the regional sales recorded in the dataset.

Europe ranks second, followed by Japan and other regions.

Regional percentages are calculated using the sum of reported regional sales.

---

## 🏢 5. Leading Video Game Publishers

| Publisher | Global Sales |
|---|---:|
| Nintendo | 1,786.54M |
| Electronic Arts | 1,110.32M |
| Activision | 727.46M |
| Sony Computer Entertainment | 607.50M |
| Ubisoft | 474.72M |

### Insight

Nintendo leads the publisher ranking.

The `Unknown` publisher category is excluded from this ranking.

---

## 📈 6. Historical Sales Trends

The dataset records its highest annual sales total in:

**2008: 678.90 million units**

Other notable annual totals include:

| Year | Global Sales |
|---|---:|
| 2006 | 521.04M |
| 2007 | 611.13M |
| 2008 | 678.90M |
| 2009 | 667.30M |
| 2010 | 600.45M |

### Important Limitation

The dataset becomes highly incomplete after 2016.

It contains:

- 3 records for 2017.
- No records for 2018.
- No records for 2019.
- 1 record for 2020.

Therefore, the decline observed in the dataset must not be interpreted as evidence of a decline in the global gaming industry.

---

## 🌏 7. Regional Gaming Preferences

The leading genres vary by region.

| Region | Leading Genre | Sales |
|---|---|---:|
| North America | Action | 877.83M |
| Europe | Action | 525.00M |
| Japan | Role-Playing | 352.31M |
| Other Regions | Action | 187.38M |

### Insight

Action dominates three of the four regions.

Japan differs from the other regions, with Role-Playing games leading regional sales.

---

## 📉 8. Average vs Median Sales

| Genre | Average Sales | Median Sales |
|---|---:|---:|
| Platform | 0.938M | 0.280M |
| Shooter | 0.792M | 0.230M |
| Role-Playing | 0.623M | 0.185M |
| Racing | 0.586M | 0.190M |
| Sports | 0.567M | 0.220M |

### Insight

Average sales are higher than median sales across all genres.

This suggests that a relatively small number of highly successful games influence average sales.

Median sales provide a useful complementary measure of typical performance.

---

# 🐍 Python Data Analysis

**Script:** `src/analysis.py`

The Python analysis module connects to PostgreSQL and executes the 12 SQL analyses.

### Main Features

- PostgreSQL connection.
- Source data validation.
- SQL query parsing.
- Automated query execution.
- Pandas DataFrame creation.
- Analysis result validation.
- CSV export.
- Execution reporting.

### Analysis Results

| Metric | Result |
|---|---:|
| PostgreSQL records | 16,597 |
| SQL analyses executed | 12 |
| CSV analysis files generated | 12 |
| Execution time | 0.19 seconds |

The generated CSV files are stored in:

```text
data/processed/analysis/
```

These files provide the input for the visualization module.

---

# 🎨 Data Visualizations

**Script:** `src/visualization.py`

The project generates **10 professional visualizations** using Matplotlib and Seaborn.

### Visualization Features

- Dark professional theme.
- High-contrast titles and labels.
- Modern color gradients.
- Clear numerical annotations.
- Consistent sales units.
- Missing-value handling.
- Data limitation notes.
- PNG exports at 300 DPI.

The generated images are stored in:

```text
dashboard/
```

## 📊 Featured Dashboards

The following five visualizations highlight the main analytical findings.

### 1️⃣ Video Games KPI Dashboard

An overview of the dataset's main indicators, including game records, worldwide sales, platforms, genres, publishers, and missing release years.

![Video Games KPI Dashboard](dashboard/01_video_games_kpi_dashboard.png)

---

### 2️⃣ Top 10 Best-Selling Video Games

A ranking of the ten highest-selling game records based on reported worldwide sales.

![Top 10 Best-Selling Video Games](dashboard/02_top_10_best_selling_games.png)

---

### 3️⃣ Global Video Game Sales by Genre

A comparison of cumulative worldwide sales across the 12 video game genres.

![Global Video Game Sales by Genre](dashboard/04_global_sales_by_genre.png)

---

### 4️⃣ Regional Video Game Sales Distribution

A visualization of reported video game sales across North America, Europe, Japan, and other regions.

![Regional Video Game Sales Distribution](dashboard/05_regional_video_game_sales.png)

---

### 5️⃣ Top Gaming Platforms by Region

A heatmap comparing the five highest-selling gaming platforms within each region.

![Top Gaming Platforms by Region](dashboard/09_top_platforms_by_region.png)

**Note:** `N/A` indicates that a platform is not among a region's Top 5. It does not mean zero sales.

---

## 📌 Additional Visualizations

The project also generates:

- Top 10 Gaming Platforms
- Top 15 Video Game Publishers
- Video Game Sales Over Time
- Top Genres by Region
- Average vs Median Sales by Genre

All ten PNG files are available in the `dashboard/` directory.

---

# 🚀 Installation and Usage

## Prerequisites

Ensure the following tools are installed:

- Python 3
- PostgreSQL
- pip
- Git

## 1. Clone the Repository

Once the repository is published, clone it using its GitHub URL:

```bash
git clone <repository-url>
cd video-games-analytics
```

## 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate the environment:

```bash
source venv/bin/activate
```

## 3. Install Dependencies

```bash
python3 -m pip install -r requirements.txt
```

## 4. Download the Dataset

Download `vgsales.csv` from Kaggle:

https://www.kaggle.com/datasets/gregorut/videogamesales

Place the file in:

```text
data/raw/vgsales.csv
```

## 5. Run Data Extraction

```bash
python3 src/extract.py
```

## 6. Run Data Transformation

```bash
python3 src/transform.py
```

The cleaned dataset will be saved to:

```text
data/processed/vgsales_clean.csv
```

## 7. Create the PostgreSQL Database

```bash
createdb video_games_analytics
```

If the database already exists, skip this command.

## 8. Create the Database Schema

```bash
psql -d video_games_analytics -v ON_ERROR_STOP=1 -f sql/schema.sql
```

## 9. Load Data into PostgreSQL

```bash
python3 src/load.py
```

## 10. Execute SQL Analyses

```bash
psql -d video_games_analytics -v ON_ERROR_STOP=1 -P pager=off -f sql/queries.sql
```

## 11. Run Python Analyses

```bash
python3 src/analysis.py
```

## 12. Generate Visualizations

```bash
python3 src/visualization.py
```

The generated PNG files will be saved in:

```text
dashboard/
```

---

# ✅ Data Validation

Several validation checks were performed throughout the project.

| Validation | Result |
|---|---|
| CSV schema validation | Passed |
| Required columns | Passed |
| Missing value identification | Passed |
| Negative sales validation | Passed |
| Sales consistency validation | Passed |
| Confirmed duplicate removal | Passed |
| PostgreSQL loading | Passed |
| Primary key uniqueness | Passed |
| SQL analysis execution | Passed |
| Python analysis execution | Passed |
| Visualization generation | Passed |

### Final Database Verification

```sql
SELECT COUNT(*)
FROM video_game_sales;
``*

Result*

```text
16597
```

*## Data Quality Considerations

- *70 records*have unknown release years.
- 261 *ecords have the publisher label*`Unknown`.
-*One confirmed duplicate record was*removed.
- Two conflicting Madden *FL*13 records remain preserved.
- Mis*ing years are excluded from tempor*l analyses.
- Regional sales may d*ffer slightly*from global sales because of*rounding.
- The dataset is incompl*te for recent years*

---

# 💡 Key Takeaways

*his project*demonstrates several important*analytical findings:

** Nintendo dominates the highest-se*ling game records*
2* PlayStation 2 leads cumulative ga*e sales by platform.
3. Action is *he highest-selling genre by total*sales.
4. North America represents*the largest share of reported*regional sales.
5. Nintendo*leads worldwide*sales by*publisher.
6. The dataset's highes* recorded annual sales total occur* in 200*.
7. Role*Playing games lead the Japanese re*ional genre ranking.
8. Average sa*es are consistently higher than me*ian sales across genres*

These findings describe*the available historical dataset r*ther than the entire global gaming*industry.

---

# 🧠 Skills Demons*rated

##*Data Engineering

- ETL pipeline d*velopment
- Data*extraction
-*Data cleaning
- Data validation
-*PostgreSQL database design
- Batch*data loading
- Transaction managem*nt
- Id*mpotent up*ert operations
- Modular Python de*elopment

## Data Analytics

- Exp*oratory data analysis
- SQL*aggregation
- Common Table Express*ons
-*Window functions
- Regional*comparisons*- Des*riptive statistics
- Trend analysi*
- KPI*reporting

## Data Visualization

* Matplotlib
- Seaborn
- Dashboard *esign
- Comparative charts
- Regio*al heat*aps
- Data storytelling
- Professi*nal reporting

---

# ⚠* Project Limitations

The dataset *as several limitations*

1. It does not represent every v*deo game released*worldwide.
2. Historical sales est*mates may contain inaccuracies.
3.*Recent years are substantially und*rrepresented.
4. Some release year**and publisher names are*missing.
5. Different platform ver*ions of the same game are separate*records.
6.*Some source records may contain un*esolved*inconsist*ncies.
7. Reported sales are*units sold, not revenue.

These*limitations should be*considered when interpreting the a*alytical results.

---

# 📚*References

### Dataset

*Video Game Sales Dataset - Kaggle]*https://www.k*ggle.com/datasets/gregorut*videogamesales)

### Original*Sales Source*
[VGChartz](https://*ww.vgchartz.com/)

### Technical*Documentation

- [Python Documenta*ion](https://docs.python.org/3*)
- [Pandas Documentation](https:/*pandas.pydata.org*docs/)
- *PostgreSQL Documentation](https://*ww.postgresql.org/docs/)
- [Matplo*lib Documentation](https://matplot*ib.org/stable/)
- *Seaborn Documentation](https://sea*orn.pydata.org/*

---

* 👨‍💻 Author

**Alpha Diallo**

Data Analyst | Python Developer | Aspering Data Engineer

### Github

*Alpha38diallo](https://github.com/alpha38diallo)

---

## ⭐ Project S*mmary

Video Games Analytics demon*trates the*development of a*complete data*processing and*analytics workflow.

The project s*ccessfully transformed **16,598 ra* records into 16,597*cleaned records**, loaded the*results*into PostgreSQL, executed **12 SQL*analyses**, generated **12 analysi* datasets**, and produced **10 pro*essional visualizations**.

It hig*lights practical skills in Python,*SQL, Postgre*QL, ETL development,*data quality management* and analytical*reporting.

**Built with Python, P*ndas, PostgreSQL, SQL, Matplotlib,*and Se*born.**