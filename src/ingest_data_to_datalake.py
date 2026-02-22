"""Data ingestion module for DuckLake.

This module provides functionality to ingest CSV files into DuckLake tables.
"""

from pathlib import Path

import duckdb

from configs import DuckLakeConfig
from main import initialize_ducklake


def _print_summary_statistics(
    conn: duckdb.DuckDBPyConnection,
    table_name: str,
) -> None:
    """Print summary statistics for the ingested table."""
    print("\n" + "=" * 60)
    print("SUMMARY STATISTICS")
    print("=" * 60)

    # Total trips
    print("\n1. Total number of trips:")
    result = conn.execute(
        f"SELECT COUNT(*) as total_trips FROM {table_name}"
    ).fetchone()
    if result:
        print(f"   Total trips: {result[0]:,}")
    else:
        print("   No data available")

    # Trips by bike type
    print("\n2. Trips by bike type:")
    try:
        df = conn.execute(f"""
            SELECT rideable_type, COUNT(*) as count
            FROM {table_name}
            GROUP BY rideable_type
            ORDER BY count DESC
        """).fetchdf()
        print(df.to_string(index=False))
    except Exception:
        print("   Column 'rideable_type' not found")

    # Trips by member type
    print("\n3. Trips by member type:")
    try:
        df = conn.execute(f"""
            SELECT member_casual, COUNT(*) as count
            FROM {table_name}
            GROUP BY member_casual
            ORDER BY count DESC
        """).fetchdf()
        print(df.to_string(index=False))
    except Exception:
        print("   Column 'member_casual' not found")

    # Trip date range
    print("\n4. Trip date range:")
    try:
        df = conn.execute(f"""
            SELECT 
                MIN(started_at) as earliest_trip,
                MAX(started_at) as latest_trip
            FROM {table_name}
        """).fetchdf()
        print(df.to_string(index=False))
    except Exception:
        print("   Column 'started_at' not found")

    # Top 10 start stations
    print("\n5. Top 10 start stations:")
    try:
        df = conn.execute(f"""
            SELECT 
                start_station_name,
                COUNT(*) as trip_count
            FROM {table_name}
            WHERE start_station_name IS NOT NULL
            GROUP BY start_station_name
            ORDER BY trip_count DESC
            LIMIT 10
        """).fetchdf()
        print(df.to_string(index=False))
    except Exception:
        print("   Column 'start_station_name' not found")

    # Sample recent trips
    print("\n6. Sample of recent trips (last 5):")
    try:
        df = conn.execute(f"""
            SELECT *
            FROM {table_name}
            ORDER BY started_at DESC
            LIMIT 5
        """).fetchdf()
        print(df.to_string(index=False))
    except Exception:
        df = conn.execute(f"""
            SELECT *
            FROM {table_name}
            LIMIT 5
        """).fetchdf()
        print(df.to_string(index=False))


def ingest_csv(
    conn: duckdb.DuckDBPyConnection,
    csv_path: str | Path,
    table_name: str,
    show_summary: bool = True,
) -> None:
    """Ingest CSV file into DuckLake table.

    Args:
        conn: Active DuckLake connection
        csv_path: Path to CSV file to ingest
        table_name: Name of the table to create
        show_summary: Whether to print summary statistics

    Raises:
        FileNotFoundError: If CSV file doesn't exist
    """
    csv_file = Path(csv_path).resolve()
    if not csv_file.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_file}")

    print(f"\nCreating table '{table_name}' from CSV...")
    conn.execute(f"DROP TABLE IF EXISTS {table_name};")

    # Create DuckLake table from CSV - DuckLake handles S3 writes
    conn.execute(f"""
        CREATE TABLE {table_name} AS
        SELECT * FROM read_csv_auto('{csv_file}');
    """)

    result = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()
    row_count = result[0] if result else 0
    print(f"✓ Successfully created table '{table_name}' with {row_count:,} rows")

    if show_summary:
        _print_summary_statistics(conn, table_name)

    print("\n" + "=" * 60)
    print("Data ingestion complete!")
    print("=" * 60 + "\n")


def main() -> None:
    """Example usage: Ingest CSV file into DuckLake."""
    config_path = Path(__file__).parent.parent / "infra" / "config.yaml"
    csv_path = Path(__file__).parent.parent / "data" / "202511-divvy-tripdata.csv"

    print(csv_path)

    # Load configuration and initialize DuckLake
    config = DuckLakeConfig.from_yaml(config_path)

    conn = initialize_ducklake(config)

    try:
        # Ingest CSV data
        ingest_csv(
            conn=conn,
            csv_path=csv_path,
            table_name="divvy_trips",
            show_summary=True,
        )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
