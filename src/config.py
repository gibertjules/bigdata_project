"""Shared configuration for the pipeline (paths, URLs, S3 access on Onyxia)."""
import os

DATASET_URL = (
    "https://huggingface.co/datasets/steamforecast/steam-launch-lever-panel-2026"
    "/resolve/main/steam-launch-lever-panel-2026.csv"
)
RAW_FILENAME = "steam-launch-lever-panel-2026.csv"

# On Onyxia, the S3 bucket is named after your user (e.g. "user-jgibert").
# Override with: export S3_BUCKET=<your-bucket>
BUCKET = os.environ.get("S3_BUCKET", os.environ.get("VAULT_TOP_DIR", "CHANGE_ME"))
PREFIX = f"{BUCKET}/bigdata_project"
RAW_PATH = f"{PREFIX}/raw/{RAW_FILENAME}"
CLEAN_PATH = f"{PREFIX}/processed/steam_clean.parquet"
RESULT_PATH = f"{PREFIX}/processed/lever_by_genre.csv"

LOCAL_DIR = os.environ.get("LOCAL_DATA_DIR", "data")


def get_fs():
    """S3 filesystem using the credentials Onyxia injects in every service."""
    import s3fs

    endpoint = os.environ.get("AWS_S3_ENDPOINT", "minio.lab.sspcloud.fr")
    return s3fs.S3FileSystem(
        client_kwargs={"endpoint_url": f"https://{endpoint}"},
        key=os.environ.get("AWS_ACCESS_KEY_ID"),
        secret=os.environ.get("AWS_SECRET_ACCESS_KEY"),
        token=os.environ.get("AWS_SESSION_TOKEN"),
    )


def open_file(path, mode="rb"):
    """Open an S3 path, or a local copy under LOCAL_DIR when RUN_LOCAL=1 (for testing)."""
    if os.environ.get("RUN_LOCAL") == "1":
        local = os.path.join(LOCAL_DIR, path.split("/bigdata_project/", 1)[-1])
        if "w" in mode:
            os.makedirs(os.path.dirname(local), exist_ok=True)
        return open(local, mode)
    return get_fs().open(path, mode)
