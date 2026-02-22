"""Example script showing how to use the refactored DuckLake modules."""

from pathlib import Path

from configs import DuckLakeConfig
from ingest_data_to_datalake import ingest_csv
from main import initialize_ducklake


def example_initialize_only():
    """Example: Just initialize DuckLake and list tables."""
    config_path = Path(__file__).parent.parent / "infra" / "config.yaml"

    # Load configuration from YAML (combines with environment variables)
    config = DuckLakeConfig.from_yaml(config_path)

    # Initialize DuckLake connection
    conn = initialize_ducklake(config)

    # List available tables
    tables = conn.execute("SHOW TABLES;").fetchdf()
    print("\nAvailable tables:")
    print(tables)

    conn.close()


def example_ingest_csv():
    """Example: Initialize DuckLake and ingest a CSV file."""
    config_path = Path(__file__).parent.parent / "infra" / "config.yaml"
    csv_path = Path(__file__).parent.parent / "data" / "202511-divvy-tripdata.csv"

    # Load configuration
    config = DuckLakeConfig.from_yaml(config_path)

    # Initialize DuckLake
    conn = initialize_ducklake(config)

    try:
        # Ingest CSV data
        ingest_csv(
            conn=conn,
            csv_path=csv_path,
            table_name="divvy_trips",
            show_summary=True,
        )

        # Query the data
        print("\n" + "=" * 60)
        print("CUSTOM QUERY EXAMPLE")
        print("=" * 60)
        result = conn.execute("""
            SELECT COUNT(*) as total_rows
            FROM divvy_trips
        """).fetchdf()
        print(result)

    finally:
        conn.close()


def example_custom_query():
    """Example: Run custom queries on existing tables."""
    config_path = Path(__file__).parent.parent / "infra" / "config.yaml"

    config = DuckLakeConfig.from_yaml(config_path)
    conn = initialize_ducklake(config)

    try:
        # Your custom queries here
        result = conn.execute("""
            SELECT * FROM information_schema.tables
            WHERE table_schema = 'main'
        """).fetchdf()

        print("\nTables in DuckLake:")
        print(result)

    finally:
        conn.close()


if __name__ == "__main__":
    print("Choose an example to run:")
    print("1. Initialize DuckLake only")
    print("2. Initialize and ingest CSV")
    print("3. Run custom queries")

    # Uncomment the example you want to run:
    # example_initialize_only()
    # example_ingest_csv()
    # example_custom_query()

    print("\nUncomment one of the example functions in __main__ to run it.")
