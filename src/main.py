"""DuckLake initialization module.

This module provides functionality to initialize and connect to DuckLake,
which uses a local DuckDB file as a catalog and S3 for data storage.
"""

from pathlib import Path

import duckdb

from configs import AWSCredentials, DuckDBCatalogConfig, DuckLakeConfig, S3Config


def _install_extensions(conn: duckdb.DuckDBPyConnection) -> None:
    """Install required DuckDB extensions."""
    print("Installing DuckDB extensions...")
    conn.execute("INSTALL ducklake;")
    conn.execute("LOAD ducklake;")


def _configure_s3_credentials(
    conn: duckdb.DuckDBPyConnection,
    aws_credentials: AWSCredentials,
    region: str,
) -> None:
    """Configure S3 credentials in DuckDB."""
    print("Configuring AWS credentials...")

    try:
        conn.execute("DROP SECRET IF EXISTS s3_secret;")
    except Exception:
        pass

    # Try credential_chain first (environment/IAM), fall back to explicit
    try:
        conn.execute(f"""
            CREATE SECRET s3_secret(
                TYPE s3,
                PROVIDER credential_chain,
                REGION '{region}'
            );
        """)
        print(f"✓ Using AWS credential_chain (environment/IAM) in region {region}")
    except Exception:
        if aws_credentials.is_complete:
            print(f"✓ Using explicit AWS credentials in region {region}")
            conn.execute(f"""
                CREATE SECRET s3_secret(
                    TYPE s3,
                    KEY_ID '{aws_credentials.access_key_id}',
                    SECRET '{aws_credentials.secret_access_key}',
                    REGION '{region}'
                );
            """)
        else:
            raise ValueError(
                "AWS credentials are required. Set AWS_ACCESS_KEY_ID and "
                "AWS_SECRET_ACCESS_KEY environment variables."
            )

    conn.execute(f"SET s3_region='{region}';")


def _attach_ducklake(
    conn: duckdb.DuckDBPyConnection,
    catalog: DuckDBCatalogConfig,
    s3: S3Config,
    override_data_path: bool = False,
) -> None:
    """Attach DuckDB file as DuckLake catalog."""
    print(f"Attaching DuckDB catalog: {catalog.db_file}...")

    override_clause = ", OVERRIDE_DATA_PATH true" if override_data_path else ""
    attach_sql = f"""
        ATTACH '{catalog.connection_string}'
            AS my_ducklake
            (DATA_PATH '{s3.bucket_path}'{override_clause});
    """

    try:
        conn.execute(attach_sql)
        print("✓ DuckLake attached successfully")
    except Exception as e:
        if "does not match existing data path" in str(e):
            print(
                "\n  DATA_PATH mismatch detected. "
                "Retrying with OVERRIDE_DATA_PATH=true..."
            )
            attach_sql = f"""
                ATTACH '{catalog.connection_string}'
                    AS my_ducklake
                    (DATA_PATH '{s3.bucket_path}', OVERRIDE_DATA_PATH true);
            """
            conn.execute(attach_sql)
            print("✓ Successfully attached with OVERRIDE_DATA_PATH")
        else:
            raise

    conn.execute("USE my_ducklake;")


def initialize_ducklake(config: DuckLakeConfig) -> duckdb.DuckDBPyConnection:
    """Initialize DuckLake connection with configuration.

    Args:
        config: Complete DuckLake configuration

    Returns:
        Connected DuckDB connection

    Raises:
        ValueError: If configuration is invalid
    """
    config.validate()

    conn = duckdb.connect()

    _install_extensions(conn)
    _configure_s3_credentials(conn, config.aws_credentials, config.s3.region)
    _attach_ducklake(conn, config.catalog, config.s3, config.override_data_path)

    print("\n" + "=" * 60)
    print("DuckLake setup complete!")
    print("=" * 60)
    print(f"Catalog: {config.catalog.db_file}")
    print(f"S3 Bucket: {config.s3.bucket_path}")
    print("=" * 60 + "\n")

    return conn


def main() -> None:
    """Example usage: Initialize DuckLake from config file."""
    config_path = Path(__file__).parent.parent / "infra" / "config.yaml"

    config = DuckLakeConfig.from_yaml(config_path)
    conn = initialize_ducklake(config)

    # Example: List tables
    tables = conn.execute("SHOW TABLES;").fetchdf()
    print("Available tables:")
    print(tables)

    conn.close()


if __name__ == "__main__":
    main()
