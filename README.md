# Big Data project – Steam Launch Levers: What Drives Week-1 Revenue?

## Authors
- GIBERT Jules
- RAWAT Umang

## Prerequisites
- An Onyxia account (namespace `user-<your-id>`, bucket named after it) with access to the S3-compatible object storage
- Onyxia service used: VS Code (PySpark flavour); S3 credentials are injected as `AWS_*` environment variables
- `mc` (MinIO client) or `aws` CLI configured with the Onyxia S3 credentials
- Python 3.10+ + dependencies in `src/requirements.txt`

## Dataset
| Field | Value |
|---|---|
| Name | Steam Launch Lever Panel 2026 (SteamForecast) |
| URL | https://huggingface.co/datasets/steamforecast/steam-launch-lever-panel-2026 |
| License | CC BY 4.0 |
| Download date | 2026-12-10 |
| Raw size | 1.24 MB (1,242,494 bytes, 1 CSV file, 10,403 rows × 19 columns) |

## Problem statement

The "Steam Launch Lever Panel 2026" dataset (Hugging Face, CC BY 4.0) contains 10,403 Steam games with an estimated week-1 revenue and several launch levers (demo, co-op/multiplayer, 10+ languages, price range, Mac/Linux support).
We want to determine which levers are associated with the highest median week-1 revenue, for games of comparable genre.
The pipeline stores the raw CSV on S3, cleans it, and produces an aggregated table "lever × genre → median revenue and relative difference", of which one result is independently recomputed and verified.

## S3 paths
| Data | Path |
|---|---|
| Bucket | `s3://<bucket>/` (your Onyxia bucket, e.g. `user-u-rawat-ece`) |
| Raw | `s3://<bucket>/bigdata_project/raw/` |
| Processed | `s3://<bucket>/bigdata_project/processed/` (`steam_clean.parquet`, `lever_by_genre.csv`, `lever_effect.csv`, `quality_report.csv`) |

## Reproduction procedure
1. Clone the repository: `git clone https://github.com/gibertjules/bigdata_project.git && cd bigdata_project`
2. Launch an Onyxia **VS Code (PySpark)** service with default settings and open a terminal (no custom Kubernetes manifest needed).
3. Install dependencies and set the bucket: `pip install -r src/requirements.txt && export S3_BUCKET=<bucket>`
4. Download the raw CSV and upload it to S3 (raw): `python src/ingest.py`
5. Clean the data, then build the final dataset: `python src/clean.py && python src/pipeline.py`
6. Check the output: `mc ls s3/<bucket>/bigdata_project/processed/`
7. Independent verification: `python src/verify.py` (must print `RESULT: PASS`)

**Restart:** `mc rm --recursive --force s3/<bucket>/bigdata_project/processed/`, then steps 5 to 7. If you get `InvalidAccessKeyId`, your S3 tokens expired: renew them in Onyxia (My account > Connect to storage) and export them again.
