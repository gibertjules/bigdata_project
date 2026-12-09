# Big Data project – [Project title]

## Authors
- LASTNAME1 Firstname1 – Gr[XX]
- RAWAT Umang – Gr[XX]

## Prerequisites
- An Onyxia account (namespace: `<user-xxxx>`) with access to the S3 object storage (MinIO)
- Onyxia service(s) used: `<e.g. Jupyter-Python / VSCode / Spark / Trino / Hop>`
- `mc` (MinIO client) or `aws` CLI configured with the Onyxia S3 credentials
- Python `<3.x>` + dependencies in `src/requirements.txt`

## Dataset
| Field | Value |
|---|---|
| Name | `<dataset name>` |
| URL | `<https://...>` |
| License | `<e.g. CC BY 4.0 / Licence Ouverte 2.0>` |
| Download date | `<YYYY-MM-DD>` |
| Raw size | `<x.x MB>` (must be between 1 and 5 MB) |

## Problem statement
[Sentence 1: context.] [Sentence 2: research question.] [Sentence 3: expected verifiable result.]

## S3 paths
| Data | Path |
|---|---|
| Bucket | `s3://<bucket>/` |
| Raw | `s3://<bucket>/bigdata_project/raw/` |
| Processed | `s3://<bucket>/bigdata_project/processed/` |

## Reproduction procedure
1. Clone the repository: `git clone https://github.com/gibertjules/bigdata_project.git && cd bigdata_project`
2. Launch the Onyxia service(s): `<service + config, or kubectl apply -f k8s/...>`
3. Download the raw data: `<command>`
4. Upload raw data to S3: `mc cp data/raw/<file> s3/<bucket>/bigdata_project/raw/`
5. Run the pipeline: `<command, e.g. python src/pipeline.py>`
6. Check the output: `mc ls s3/<bucket>/bigdata_project/processed/`
7. Independent verification: `<command, e.g. python src/verify.py>`

**Restart:** `<how to rerun from scratch, e.g. mc rm --recursive --force s3/<bucket>/bigdata_project/processed/ then step 5>`
