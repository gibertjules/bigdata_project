"""Step 3 - processing: from cleaned games to the final dataset.
"""
import numpy as np
import pandas as pd
import config

BINARY_LEVERS = ["T_has_demo", "T_supports_coop", "T_languages_high",
                 "platform_mac", "platform_linux"]
ALL_LEVERS = BINARY_LEVERS + ["T_price_bin"]
MIN_GROUP = 30 


def main():
    print(f"[read]  {config.CLEAN_PATH}")
    with config.open_file(config.CLEAN_PATH, "rb") as f:
        df = pd.read_parquet(f)
    everything = df.assign(genre_cluster="all")
    data = pd.concat([df, everything], ignore_index=True)

    # dataset 1:
    parts = []
    for lever in ALL_LEVERS:
        g = (data.groupby([lever, "genre_cluster"])["week1_usd"]
                 .agg(n_games="count", median_week1_usd="median", mean_week1_usd="mean")
                 .reset_index()
                 .rename(columns={lever: "value"}))
        g.insert(0, "lever", lever)
        g["value"] = g["value"].astype(str)
        parts.append(g)
    summary = pd.concat(parts, ignore_index=True).round(2)
    print(f"[write] {config.RESULT_PATH}  ({len(summary)} rows)")
    with config.open_file(config.RESULT_PATH, "wb") as f:
        summary.to_csv(f, index=False)

    # dataset 2:
    rows = []
    for lever in BINARY_LEVERS:
        sub = summary[summary.lever == lever]
        for genre, s in sub.groupby("genre_cluster"):
            s = s.set_index("value")
            if not {"0", "1"} <= set(s.index):
                continue
            n0, n1 = s.loc["0", "n_games"], s.loc["1", "n_games"]
            m0, m1 = s.loc["0", "median_week1_usd"], s.loc["1", "median_week1_usd"]
            ok = min(n0, n1) >= MIN_GROUP and m0 > 0
            rows.append({"lever": lever, "genre_cluster": genre,
                         "n_without": n0, "n_with": n1,
                         "median_without_usd": m0, "median_with_usd": m1,
                         "uplift_pct": round((m1 / m0 - 1) * 100, 1) if ok else np.nan})
    effect = pd.DataFrame(rows)
    epath = f"{config.PREFIX}/processed/lever_effect.csv"
    print(f"[write] {epath}  ({len(effect)} rows)")
    with config.open_file(epath, "wb") as f:
        effect.to_csv(f, index=False)

    print("\nOverall effect of each lever on median week-1 revenue:")
    print(effect[effect.genre_cluster == "all"]
          .sort_values("uplift_pct", ascending=False).to_string(index=False))


if __name__ == "__main__":
    main()
