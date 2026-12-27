# Threat model — GridFlow

## Assets
- Raw ANEEL downloads and their source metadata/checksums.
- Normalized project-month snapshots and SQLite serving database.
- AWS credentials, private S3 buckets and published objects.
- Pipeline code, dependency graph and generated quality reports.

## Trust boundaries
The CKAN catalog, resource download hosts, downloaded CSV/Parquet/ZIP files, local filesystem, SQLite database and optional AWS account are separate trust boundaries. Catalog metadata and downloaded bytes are external input, even when the catalog is an official public source.

## Principal threats
- Compromised or malformed catalog metadata and redirected downloads.
- Oversized or malicious ZIP/CSV/Parquet inputs causing resource exhaustion.
- Schema drift, encoding changes, invalid dates and incorrect numeric parsing.
- Duplicate or conflicting project-month records corrupting historical snapshots.
- Accidental publication of raw data or credentials to a public S3 bucket.
- Excessive IAM permissions or leaked AWS credentials.
- Treating a snapshot reference month as an installation/connection date.

## Baseline controls in the project
- HTTPS-only initial download URLs and default TLS certificate validation.
- SHA-256 manifest for downloaded resources.
- Required-field validation, non-negative capacity checks and project-month deduplication.
- Explicit snapshot grain and source semantics in the data contract.
- Optional S3 publishing with checksum metadata and server-side encryption.
- No credentials committed to the repository; use IAM roles or the AWS credential chain.

## Residual risks and deployment requirements
The real ANEEL download and S3 publication have not been exercised as part of this review. Before scheduled or public operation, validate redirect targets, enforce download and decompression limits, add schema-change alerts, use a least-privilege IAM role, block public bucket access, enable versioning/lifecycle policies where appropriate, and test restore procedures. This document is a design aid, not a security certification.
