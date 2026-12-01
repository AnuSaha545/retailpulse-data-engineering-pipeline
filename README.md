# RetailPulse — Retail Sales Data Engineering Pipeline

RetailPulse is an end-to-end retail sales data engineering project built with Python and PostgreSQL. It implements a structured ETL pipeline to ingest raw retail data, clean and validate records, load a dimensional data warehouse, and perform SQL-based sales analytics.

The project demonstrates core data engineering concepts including data ingestion, data quality management, relational database design, dimensional modeling, batch processing, pipeline orchestration, logging, and automated testing.

## Project Overview

RetailPulse processes retail sales data through multiple layers:

1. Extract data from CSV source files.
2. Load source records into a raw PostgreSQL schema.
3. Transform and validate data in the staging layer.
4. Separate invalid records for data quality analysis.
5. Load cleaned data into a dimensional warehouse.
6. Execute SQL analytics on the warehouse.
7. Validate pipeline results and log execution details.

## Architecture

```text
                 CSV Source Files
                        |
                        v
               Data Extraction
                        |
                        v
              Raw PostgreSQL Layer
                        |
                        v
             Staging Transformation
             /                  \
            v                    v
     Valid Records        Rejected Records
            |
            v
       Data Cleaning
            |
            v
    Dimensional Warehouse
     /        |         \
    v         v          v
 Customer   Product     Date
 Dimension Dimension  Dimension
     \        |         /
              v
          Fact Sales
              |
              v
       SQL Sales Analytics
              |
              v
     Pipeline Validation
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Database | PostgreSQL |
| Data Processing | Pandas |
| Database Connectivity | SQLAlchemy |
| Data Source | CSV |
| Testing | Pytest |
| Logging | Python logging |
| Version Control | Git, GitHub |

## Dataset

The project uses synthetic retail sales data generated for pipeline development and testing.

| Dataset | Records |
|---|---:|
| Orders | 1,000 |
| Customers | 100 |
| Products | 30 |

The source data includes deliberately introduced data quality issues, such as invalid quantities, invalid dates, negative unit prices, missing customer locations, and missing product categories.

These records are used to test the pipeline's cleaning, validation, and rejection logic.

## Database Design

RetailPulse uses three PostgreSQL schemas to separate data processing stages.

### 1. Raw Layer

The raw layer stores source data as received from the CSV files.

Characteristics:
- Source fields are stored as text.
- Ingestion metadata is maintained.
- Each record has a unique raw row identifier.
- Source file and batch information are recorded.
- Raw ingestion is transactional.
- Re-running ingestion for the same source file replaces its previous raw records to avoid duplication.

### 2. Staging Layer

The staging layer contains cleaned and validated data.

Tables:
- `staging.orders`
- `staging.customers`
- `staging.products`
- `staging.rejected_orders`

Data processing includes:
- Data type conversion
- Field trimming and normalization
- Missing-value handling
- Order validation
- Invalid record rejection
- Rejection reason tracking

### 3. Warehouse Layer

The warehouse follows a dimensional star schema.

**Dimension tables**

- `warehouse.dim_customer` — customer attributes
- `warehouse.dim_product` — product attributes
- `warehouse.dim_date` — date-related attributes

**Fact table**

- `warehouse.fact_sales` — sales transactions and measures

The fact table grain is one row per order line. It contains dimension keys, sales measures, and the source raw row identifier.

## Data Quality and Validation

The pipeline performs data quality checks during staging and after warehouse loading.

Validation includes:
- Required field validation
- Order quantity and unit price validation
- Date validation
- Customer and product key checks
- Rejected record tracking
- Duplicate fact source identifier checks
- Missing dimension reference checks
- Staging record count checks

Invalid orders are stored separately in `staging.rejected_orders` with rejection reasons.

## SQL Analytics

The project includes SQL queries for retail sales analysis:

- Monthly completed sales revenue
- Revenue by product category
- Top 10 customers by sales
- Order status summary

These queries demonstrate SQL aggregation, joins, grouping, filtering, and analytical querying against a dimensional warehouse.

## Project Structure

```text
RetailPulse/
├── data/
│   ├── raw/
│   │   ├── customers.csv
│   │   ├── orders.csv
│   │   └── products.csv
│   └── processed/
├── src/
│   ├── database/
│   │   └── connection.py
│   ├── extraction/
│   │   ├── __init__.py
│   │   └── extract.py
│   ├── loading/
│   │   ├── raw_loader.py
│   │   └── warehouse_loader.py
│   ├── transformation/
│   │   ├── clean_dimensions.py
│   │   ├── order_validation.py
│   │   └── stage_data.py
│   ├── validation/
│   │   └── pipeline_checks.py
│   ├── generate_data.py
│   ├── pipeline.py
│   ├── warehouse_pipeline.py
│   ├── full_pipeline.py
│   └── logging_config.py
├── sql/
│   ├── 01_create_staging_tables.sql
│   ├── 02_create_warehouse.sql
│   └── 03_sales_analytics.sql
├── tests/
│   ├── test_clean_dimensions.py
│   ├── test_extract.py
│   ├── test_order_validation.py
│   └── test_pipeline_checks.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or later
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/AnuSaha545/retailpulse-data-engineering-pipeline.git
cd retailpulse-data-engineering-pipeline
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE retailpulse;
```

Configure the database connection using the environment variables expected by `src/database/connection.py`.

Keep database credentials in your local `.env` file. Do not commit credentials or other secrets to version control.

### 5. Initialize the database schemas

Execute the SQL scripts in the following order:

```text
sql/01_create_staging_tables.sql
sql/02_create_warehouse.sql
```

The first script creates the staging tables. The second creates the dimensional warehouse tables.

### 6. Run the pipeline

Execute the end-to-end pipeline from the project root:

```bash
python -m src.full_pipeline
```

The pipeline performs extraction, raw ingestion, staging transformation, warehouse loading, and validation.

## Testing

The project includes unit tests for extraction, order validation, dimension cleaning, and pipeline validation logic.

Run the test suite:

```bash
python -m pytest -v
```

The current test suite contains **16 tests**, covering core transformation and validation behavior.

## Logging

Pipeline execution logs are written to the console and to:

```text
logs/retailpulse.log
```

Logs include pipeline execution steps, record counts, validation results, and error details.

## Validation Results

The pipeline has been tested with the synthetic source datasets.

| Validation Metric | Result |
|---|---:|
| Raw orders | 1,000 |
| Valid staging orders | 997 |
| Rejected orders | 3 |
| Staging customers | 100 |
| Staging products | 30 |
| Warehouse fact sales | 997 |
| Duplicate fact source IDs | 0 |
| Missing customer references | 0 |
| Missing product references | 0 |
| Missing date references | 0 |

The end-to-end pipeline completed successfully, and all 16 unit tests passed.

## Key Data Engineering Concepts Demonstrated

- ETL pipeline design
- CSV data ingestion
- PostgreSQL schema management
- Raw, staging, and warehouse data layers
- Data cleaning and validation
- Rejected record handling
- Transactional data loading
- Idempotent raw ingestion
- Dimensional modeling and star schema
- Fact and dimension table design
- SQL analytics
- Logging and error handling
- Automated unit testing
