output "s3_bucket_name" {
  description = "Name of the S3 bucket for DuckDB data"
  value       = aws_s3_bucket.duckdb_bucket.id
}

output "s3_bucket_arn" {
  description = "ARN of the S3 bucket for DuckDB data"
  value       = aws_s3_bucket.duckdb_bucket.arn
}

output "s3_bucket_region" {
  description = "Region of the S3 bucket"
  value       = local.config.aws.region
}

output "s3_bucket_prefix" {
  description = "Prefix/folder within the S3 bucket for DuckDB data"
  value       = local.config.aws.s3_bucket_prefix
}
