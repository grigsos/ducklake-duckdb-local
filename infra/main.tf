# Load configuration from YAML file
locals {
  config = yamldecode(file("${path.module}/config.yaml"))
}

provider "aws" {
  region = local.config.aws.region
}

# S3 Bucket for DuckDB-based DuckLake
resource "aws_s3_bucket" "duckdb_bucket" {
  bucket = local.config.aws.s3_bucket

  tags = {
    Name        = "${local.config.project.name} DuckDB Data Bucket"
    Environment = local.config.project.environment
    ManagedBy   = "terraform"
  }
}

# S3 Bucket versioning
resource "aws_s3_bucket_versioning" "duckdb_bucket_versioning" {
  bucket = aws_s3_bucket.duckdb_bucket.id

  versioning_configuration {
    status = "Enabled"
  }
}
