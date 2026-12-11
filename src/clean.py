"""Step 2 - data quality checks and cleaning.

Reads the raw CSV from S3, counts the rows affected by each quality issue,
fixes them, and writes the cleaned dataset plus a quality report to S3.
"""
import numpy as np
import pandas as pd
import config

LEVER_COLS = ["T_has_demo", "T_supports_coop", "T_languages_high",
              "has_metacritic_score", "is_mature_content",
              "platform_mac", "platform_linux"]


def main():
    print(f"[read]  {config.RAW_PATH}")
    with config.open_file(config.RAW_PATH, "rb") as f:
        df = pd.read_csv(f)
    n_raw = len(df)
    report = []  # (issue, rows_affected, treatment)

    def log(issue, n, treatment):
        report.append({"issue": issue, "rows_affected": int(n), "treatment": treatment})
        print(f"{issue:<45} {int(n):>6}  -> {treatment}")

    log("rows in raw file", n_raw, "-")
    log("missing values (all cells)", df.isna().sum().sum(), "rows with missing key fields dropped")

    # 1. missing key fields
    key_cols = ["appid", "release_date", "y_week1_cents"]
    bad = df[key_cols].isna().any(axis=1)
    log("missing appid / release_date / revenue", bad.sum(), "dropped")
    df = df[~bad]

    # 2. duplicates
    log("exact duplicate rows", df.duplicated().sum(), "dropped")
    df = df.drop_duplicates()
    log("duplicate appid (after exact dedup)", df.appid.duplicated().sum(), "kept first")
    df = df.drop_duplicates(subset="appid", keep="first")

    # 3. invalid dates
    d = pd.to_datetime(df.release_date, errors="coerce")
    log("invalid release_date", d.isna().sum(), "dropped")
    df = df[d.notna()].copy()
    d = d[d.notna()]

    # 4. revenue <= 0 (log undefined)
    bad = df.y_week1_cents <= 0
    log("revenue <= 0", bad.sum(), "dropped")
    df, d = df[~bad].copy(), d[~bad]

    # 5. derived columns inconsistent with their source
    bad = d.dt.year != df.release_year
    log("release_year != year(release_date)", bad.sum(), "recomputed")
    df["release_year"] = d.dt.year

    bad = d.dt.month != df.T_release_month
    log("T_release_month != month(release_date)", bad.sum(), "recomputed")
    df["T_release_month"] = d.dt.month

    # The dataset page documents y_log_week1 as log10(cents), but it is ln(cents).
    doc_mismatch = (np.log10(df.y_week1_cents) - df.y_log_week1).abs() > 1e-3
    log("y_log_week1 documented as log10 but is ln", doc_mismatch.sum(),
        "documented; column kept (natural log)")
    bad = (np.log(df.y_week1_cents) - df.y_log_week1).abs() > 1e-3
    log("y_log_week1 != ln(y_week1_cents)", bad.sum(), "recomputed")
    df["y_log_week1"] = np.log(df.y_week1_cents)

    # 6. binary columns with values other than 0/1
    n_bad = 0
    for c in LEVER_COLS:
        b = ~df[c].isin([0, 1])
        n_bad += b.sum()
        df = df[~b]
    log("binary column not in {0,1}", n_bad, "dropped")

    # 7. unknown categories
    valid_bins = {"0_under_5", "1_5_to_10", "2_10_to_20", "3_20_to_30", "4_30_plus"}
    bad = ~df.T_price_bin.isin(valid_bins)
    log("unknown T_price_bin", bad.sum(), "dropped")
    df = df[~bad]

    # 8. titles: stray spaces, trademark symbols (for readability only)
    stripped = df.name.astype(str).str.strip()
    log("name with leading/trailing spaces", (stripped != df.name).sum(), "stripped")
    df["name"] = stripped

    # 9. flags (rows kept, but marked)
    log("low-trust revenue (source_quality = D)", (df.source_quality == "D").sum(),
        "kept, flagged is_low_trust")
    df["is_low_trust"] = (df.source_quality == "D").astype(int)

    q1, q3 = df.y_log_week1.quantile([0.25, 0.75])
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    out = (df.y_log_week1 < lo) | (df.y_log_week1 > hi)
    log("revenue outliers (IQR on log10)", out.sum(), "kept, flagged is_outlier")
    df["is_outlier"] = out.astype(int)

    df["week1_usd"] = df.y_week1_cents / 100.0
    log("rows after cleaning", len(df), "-")

    print(f"[write] {config.CLEAN_PATH}  ({len(df)} rows)")
    with config.open_file(config.CLEAN_PATH, "wb") as f:
        df.to_parquet(f, index=False)
    qpath = f"{config.PREFIX}/processed/quality_report.csv"
    print(f"[write] {qpath}")
    with config.open_file(qpath, "wb") as f:
        pd.DataFrame(report).to_csv(f, index=False)


if __name__ == "__main__":
    main()
