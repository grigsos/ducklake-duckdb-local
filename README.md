# DuckLake Local - DuckDB with S3 Storage

This project sets up DuckDB with DuckLake on S3 using a local DuckDB file as the catalog database. DuckLake stores metadata in a local DuckDB file and actual data in Parquet format on S3.

## Setup

### Prerequisites

- Python 3.12+
- Terraform 1.14+
- AWS account with S3 access and write permissions
- uv (Python package manager)

### Quick Start

1. **Create configuration file:**
   ```bash
   cd infra
   cp config.yaml.example config.yaml
   # Edit config.yaml with your settings
   ```

2. **Set AWS credentials (only required environment variables):**
   ```bash
   export AWS_ACCESS_KEY_ID=your_access_key
   export AWS_SECRET_ACCESS_KEY=your_secret_key
   ```

3. **Install dependencies:**
   ```bash
   uv sync
   ```

4. **Deploy infrastructure:**
   ```bash
   cd infra
   terraform init
   terraform apply
   ```

5. **Run the application:**
   ```bash
   uv run python src/main.py
   ```

### Configuration

All settings are managed through `infra/config.yaml`:

```yaml
# AWS Configuration
aws:
  region: "eu-west-1"
  s3_bucket: "your-bucket-name"
  s3_bucket_prefix: "duckdb"

# DuckDB Configuration
duckdb:
  catalog_file: "metadata.ducklake"  # Local DuckDB file for catalog metadata
  db_file: "ducklake.db"  # Local DuckDB file for stateful connections
  override_data_path: false

# Project Configuration
project:
  environment: "development"
  identifier_prefix: "your-project"
```

**Only AWS credentials need to be environment variables:**
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

## Usage

### 1. Set Up DuckLake Connection

Run the main script to set up the DuckLake connection:

```bash
uv run python src/main.py
```

The script will:
1. Load configuration from `infra/config.yaml`
2. Install and load the `ducklake` extension
3. Configure AWS credentials using `CREATE SECRET`
4. Attach your local DuckDB file as a DuckLake catalog with the specified S3 data path
5. Set the DuckLake as the active database

### 2. Ingest CSV Data into DuckLake

To ingest a CSV file into DuckLake:

```bash
uv run python src/ingest_data_to_datalake.py
```

This script will:
1. Load configuration from `infra/config.yaml`
2. Read the CSV file from `data/202511-divvy-tripdata.csv`
3. Create a table in DuckLake directly from the CSV (DuckLake handles S3 writes automatically)
4. Run summary queries to verify the data

### 3. Query Data Using DuckDB CLI

You can also query your data directly using the DuckDB CLI:

```bash
# Start DuckDB
duckdb

# Install the DuckLake extension
D install ducklake;
D load ducklake;

# Attach your DuckLake catalog (replace with your values from config.yaml)
D ATTACH 'ducklake:metadata.ducklake' AS my_ducklake (DATA_PATH 's3://<YOUR_BUCKET>/<YOUR_PREFIX>/');

# Use the DuckLake catalog
D use my_ducklake;

# Set AWS region for S3 access
D SET s3_region='<YOUR_REGION>';

# Query your data
D SELECT * FROM divvy_trips LIMIT 10;
```

**Getting your connection parameters:**
- `YOUR_BUCKET`: From `infra/config.yaml` under `aws.s3_bucket`
- `YOUR_PREFIX`: From `infra/config.yaml` under `aws.s3_bucket_prefix`
- `YOUR_REGION`: From `infra/config.yaml` under `aws.region`

**Note:** DuckDB will use your AWS credentials from environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) to access S3.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  infra/config.yaml                      │
│  (Single source of truth for all configuration)         │
└──────────────────┬──────────────────┬───────────────────┘
                   │                  │
                   ▼                  ▼
         ┌─────────────────┐  ┌──────────────────┐
         │  Terraform      │  │  Python          │
         │  (infra/)       │  │  (src/)          │
         │                 │  │                  │
         │  Uses locals:   │  │  Uses:           │
         │  config.aws.*   │  │  DuckLakeConfig  │
         │                 │  │  .from_yaml()    │
         └────────┬────────┘  └─────────┬────────┘
                  │                     │
                  ▼                     ▼
         ┌─────────────────────────────────────┐
         │     Storage Architecture            │
         │  ┌─────────────┐  ┌──────────────┐ │
         │  │ S3 Bucket   │  │ Local DuckDB │ │
         │  │ (Data Lake) │  │ (Catalog)    │ │
         │  └─────────────┘  └──────────────┘ │
         └─────────────────────────────────────┘
                         ▲
                         │
                  ┌──────┴──────┐
                  │   DuckDB    │
                  │ (Query Eng) │
                  └─────────────┘
```

### Environment Variables (Only 2 Required!)
- `AWS_ACCESS_KEY_ID` → AWS credentials for S3 access
- `AWS_SECRET_ACCESS_KEY` → AWS credentials for S3 access  

