""" independent verification of the final result: The pipeline (clean.py + pipeline.py) uses pandas + parquet
"""
import csv
import io
import statistics
from collections import defaultdict

import config
BINARY_LEVERS = ["T_has_demo", "T_supports_coop", "T_languages_high",
                 "platform_mac", "platform_linux"]
MIN_GROUP = 30
def main():
    groups = defaultdict(list) 
    seen = set()
    with config.open_file(config.RAW_PATH, "rb") as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
            if row["appid"] in seen or not row["y_week1_cents"] or int(row["y_week1_cents"]) <= 0:
                continue
            seen.add(row["appid"])
            usd = int(row["y_week1_cents"]) / 100.0
            for lever in BINARY_LEVERS:
                v = row[lever]
                groups[(lever, v, row["genre_cluster"])].append(usd)
                groups[(lever, v, "all")].append(usd)

    import pandas as pd
    with config.open_file(f"{config.PREFIX}/processed/lever_effect.csv", "rb") as f:
        effect = pd.read_csv(f)

  n_ok = n_bad = 0
    for r in effect.itertuples():
        w = groups[(r.lever, "0", r.genre_cluster)]
        x = groups[(r.lever, "1", r.genre_cluster)]
        m0, m1 = statistics.median(w), statistics.median(x)
        ok = (len(w) == r.n_without and len(x) == r.n_with
              and abs(m0 - r.median_without_usd) < 0.01
              and abs(m1 - r.median_with_usd) < 0.01)
        if min(len(w), len(x)) >= MIN_GROUP and m0 > 0:
            ok = ok and abs(round((m1 / m0 - 1) * 100, 1) - r.uplift_pct) < 0.11
        n_ok += ok
        n_bad += not ok
        if not ok or r.genre_cluster == "all":
            print(f"{'OK ' if ok else 'BAD'} {r.lever:<18} {r.genre_cluster:<14} "
                  f"independent: n=({len(w)},{len(x)}) medians=({m0:.2f},{m1:.2f}) | "
                  f"pipeline: n=({r.n_without},{r.n_with}) "
                  f"medians=({r.median_without_usd:.2f},{r.median_with_usd:.2f}) "
                  f"uplift={r.uplift_pct}%")

    print(f"\nVerified {n_ok + n_bad} rows of lever_effect.csv: {n_ok} match, {n_bad} differ.")
    print("RESULT: PASS" if n_bad == 0 else "RESULT: FAIL")
    raise SystemExit(0 if n_bad == 0 else 1)

if __name__ == "__main__":
    main()
