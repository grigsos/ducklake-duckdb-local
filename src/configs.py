"""Configuration classes for DuckLake setup."""

import os
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class S3Config:
    """S3 configuration for DuckLake data storage."""

    bucket: str
    region: str
    prefix: str = ""

    @property
    def bucket_path(self) -> str:
        """Get full S3 bucket path with prefix."""
        if self.prefix:
            return f"s3://{self.bucket}/{self.prefix}"
        return f"s3://{self.bucket}"

    @classmethod
    def from_yaml(cls, config_path: str | Path) -> "S3Config":
        """Load S3 config from YAML file."""
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        aws_config = config.get("aws", {})
        return cls(
            bucket=aws_config.get("s3_bucket", ""),
            region=aws_config.get("region", "eu-west-1"),
            prefix=aws_config.get("s3_bucket_prefix", ""),
        )

    @classmethod
    def from_env(cls) -> "S3Config":
        """Load S3 config from environment variables."""
        return cls(
            bucket=os.getenv("S3_BUCKET", ""),
            region=os.getenv("AWS_REGION", "eu-west-1"),
            prefix=os.getenv("S3_BUCKET_PREFIX", ""),
        )


@dataclass
class DuckDBCatalogConfig:
    """DuckDB catalog configuration for DuckLake."""

    db_file: str | None = "metadata.ducklake"

    @property
    def connection_string(self) -> str:
        """Get DuckDB connection string for DuckLake catalog."""
        if self.db_file:
            return f"ducklake:{self.db_file}"
        return "ducklake:metadata.ducklake"

    @classmethod
    def from_yaml(cls, config_path: str | Path) -> "DuckDBCatalogConfig":
        """Load DuckDB catalog config from YAML file."""
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        duckdb_config = config.get("duckdb", {})
        catalog_file = duckdb_config.get("catalog_file", "metadata.ducklake")

        return cls(db_file=catalog_file)

    @classmethod
    def from_env(cls) -> "DuckDBCatalogConfig":
        """Load DuckDB catalog config from environment variables."""
        return cls(
            db_file=os.getenv("DUCKDB_CATALOG_FILE", "metadata.ducklake"),
        )


@dataclass
class AWSCredentials:
    """AWS credentials for S3 access."""

    access_key_id: str | None = None
    secret_access_key: str | None = None

    @classmethod
    def from_env(cls) -> "AWSCredentials":
        """Load AWS credentials from environment variables."""
        return cls(
            access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        )

    @property
    def is_complete(self) -> bool:
        """Check if both credentials are provided."""
        return bool(self.access_key_id and self.secret_access_key)


@dataclass
class DuckLakeConfig:
    """Complete DuckLake configuration."""

    s3: S3Config
    catalog: DuckDBCatalogConfig
    aws_credentials: AWSCredentials
    override_data_path: bool = False

    @classmethod
    def from_yaml(cls, config_path: str | Path) -> "DuckLakeConfig":
        """Load complete config from YAML file and environment."""
        config_path = Path(config_path)

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        s3_config = S3Config.from_yaml(config_path)
        catalog_config = DuckDBCatalogConfig.from_yaml(config_path)
        aws_credentials = AWSCredentials.from_env()

        duckdb_config = config.get("duckdb", {})
        override_data_path = duckdb_config.get("override_data_path", False)

        return cls(
            s3=s3_config,
            catalog=catalog_config,
            aws_credentials=aws_credentials,
            override_data_path=override_data_path,
        )

    def validate(self) -> None:
        """Validate that all required configuration is present."""
        if not self.catalog.db_file:
            raise ValueError(
                "DuckDB catalog file is required. Check 'catalog_file' in config."
            )
        if not self.s3.bucket:
            raise ValueError("S3 bucket is required.")
