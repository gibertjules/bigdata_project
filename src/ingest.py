"""Step 1 - Download the raw CSV and upload it unchanged to Onyxia S3 (raw zone).

Usage:  python src/ingest.py
"""
import hashlib
import os
from datetime import datetime, timezone

import requests

from config import DATASET_URL, LOCAL_DIR, RAW_FILENAME, RAW_PATH, get_fs


def main():
    os.makedirs(LOCAL_DIR, exist_ok=True)
    local = os.path.join(LOCAL_DIR, RAW_FILENAME)

    print(f"[{datetime.now(timezone.utc).isoformat()}] Downloading {DATASET_URL}")
    r = requests.get(DATASET_URL, timeout=60)
    r.raise_for_status()
    with open(local, "wb") as f:
        f.write(r.content)

    size_mb = len(r.content) / 1e6
    sha = hashlib.sha256(r.content).hexdigest()
    print(f"Saved {local}: {size_mb:.2f} MB, sha256={sha}")
    assert 1 <= size_mb <= 5, "Raw data must be between 1 and 5 MB"

    fs = get_fs()
    fs.put(local, RAW_PATH)
    print(f"Uploaded to s3://{RAW_PATH}")
    print(fs.ls(os.path.dirname(RAW_PATH), detail=True))


if __name__ == "__main__":
    main()
