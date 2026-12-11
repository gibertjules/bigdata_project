"""Benchmark used in the report: pandas vs DuckDB vs PySpark on the same query.

Query: median week-1 revenue by (T_supports_coop, genre_cluster), from the raw CSV.
Run at x1 (the real file) and x100 (the file repeated 100 times, ~1M rows).
Usage: python src/bench.py /tmp/steam.csv
"""
import os
import sys
import time

import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/steam.csv"
RUNS = 3


def timed(fn):
    best, out = None, None
    for _ in range(RUNS):
        t = time.perf_counter()
        out = fn()
        dt = time.perf_counter() - t
        best = dt if best is None else min(best, dt)
    return best, out


def run_pandas(path):
    df = pd.read_csv(path)
    return df.groupby(["T_supports_coop", "genre_cluster"])["y_week1_cents"].median()


def run_duckdb(path):
    import duckdb
    return duckdb.sql(
        f"SELECT T_supports_coop, genre_cluster, median(y_week1_cents) m "
        f"FROM read_csv_auto('{path}') GROUP BY 1, 2").fetchall()


def make_spark_runner():
    from pyspark.sql import SparkSession
    t = time.perf_counter()
    spark = SparkSession.builder.master("local[*]").appName("bench").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    startup = time.perf_counter() - t

    def run(path):
        df = spark.read.csv(path, header=True, inferSchema=True)
        df.createOrReplaceTempView("t")
        return spark.sql("SELECT T_supports_coop, genre_cluster, percentile(y_week1_cents, 0.5) m "
                         "FROM t GROUP BY 1, 2").collect()
    return run, startup


def main():
    big = "/tmp/steam_x100.csv"
    if not os.path.exists(big):
        df = pd.read_csv(SRC)
        pd.concat([df] * 100, ignore_index=True).to_csv(big, index=False)
    sizes = {"x1": SRC, "x100": big}

    want = sys.argv[2].split(",") if len(sys.argv) > 2 else ["pandas", "duckdb", "pyspark"]
    engines = {}
    spark_startup = None
    if "pandas" in want:
        engines["pandas"] = run_pandas
    if "duckdb" in want:
        try:
            import duckdb  # noqa: F401
            engines["duckdb"] = run_duckdb
        except ImportError:
            print("[skip] duckdb: pip install duckdb")
    if "pyspark" in want:
        try:
            engines["pyspark"], spark_startup = make_spark_runner()
        except Exception as e:  # pyspark / java not available
            print(f"[skip] pyspark: {e}")

    rows = []
    for scale, path in sizes.items():
        n = sum(1 for _ in open(path)) - 1
        for name, fn in engines.items():
            best, _ = timed(lambda: fn(path))
            rows.append({"scale": scale, "rows": n, "file_MB": round(os.path.getsize(path) / 1e6, 1),
                         "engine": name, "best_of_3_seconds": round(best, 3)})
            print(rows[-1])
    print()
    print(pd.DataFrame(rows).to_string(index=False))
    if spark_startup is not None:
        print(f"\nSpark session startup (not included above): {spark_startup:.1f} s")


if __name__ == "__main__":
    main()
