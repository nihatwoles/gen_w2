"""Tapşırıq 5: pandas və Polars Lazy API müqayisəsi (3 ölçmənin ortası + explain())."""
import time
from pathlib import Path
import numpy as np
import polars as pl
from src.clean import CITY_MAP, NUMERIC_SID, OUTLIER_THRESHOLD
from src.merge_and_analyze import run_merge_and_analytics


def build_polars_lazy(base_dir: Path = Path(".")):
    orders_path = base_dir / f"orders_{NUMERIC_SID}.csv"
    customers_path = base_dir / f"customers_{NUMERIC_SID}.jsonl"

    lf_cust = (
        pl.scan_ndjson(customers_path)
        .unique(subset=["customer_id"], keep="first")
        .with_columns(
            pl.col("city")
            .str.strip_chars()
            .str.to_lowercase()
            .replace(CITY_MAP)
            .alias("city")
        )
        .select(["customer_id", "city"])
    )

    lf_ord = (
        pl.scan_csv(orders_path, null_values=["N/A"])
        .unique()
        .filter(pl.col("amount").is_not_null())
        .filter(pl.col("amount") >= 0)
        .with_columns(
            pl.col("order_date").str.to_date("%d.%m.%Y"),
            pl.col("status").str.strip_chars().str.to_lowercase(),
        )
        .filter(pl.col("order_date") <= pl.date(2026, 12, 31))
        .filter(pl.col("amount") <= OUTLIER_THRESHOLD)
        .filter(pl.col("status") == "completed")
        .join(lf_cust, on="customer_id", how="inner")
        .with_columns(pl.col("order_date").dt.month().alias("month"))
        .group_by(["city", "month"])
        .agg(pl.col("amount").sum().alias("revenue"))
        .sort(["city", "month"])
    )
    return lf_ord


def run_polars_pivot(base_dir: Path = Path(".")):
    lf = build_polars_lazy(base_dir)
    df = lf.collect()
    piv = df.pivot(on="month", index="city", values="revenue").sort("city")
    cols = ["city"] + [str(m) for m in range(1, 13)]
    return piv.select(cols)


def run_benchmark(base_dir: Path = Path("."), runs: int = 3):
    # Doğruluq yoxlaması (pandas == Polars)
    pd_res = run_merge_and_analytics(base_dir, save_log=False)
    pivot_pd = pd_res["pivot"]
    pivot_pl = run_polars_pivot(base_dir)

    pl_as_pd = pivot_pl.to_pandas().set_index("city")
    pl_as_pd.columns = [int(c) for c in pl_as_pd.columns]
    max_diff = float((pivot_pd - pl_as_pd).abs().max().max())
    assert max_diff < 1e-6, f"pandas və Polars nəticələri fərqlidir: {max_diff}"

    # 3 ölçmənin ortası
    pd_times, pl_times = [], []
    for _ in range(runs):
        t0 = time.perf_counter()
        run_merge_and_analytics(base_dir, save_log=False)
        pd_times.append(time.perf_counter() - t0)

        t0 = time.perf_counter()
        run_polars_pivot(base_dir)
        pl_times.append(time.perf_counter() - t0)

    pd_avg = float(np.mean(pd_times))
    pl_avg = float(np.mean(pl_times))
    speedup = pd_avg / pl_avg
    explain_text = build_polars_lazy(base_dir).explain(optimized=True)

    return {
        "max_diff": max_diff,
        "pd_times": pd_times,
        "pl_times": pl_times,
        "pd_avg": pd_avg,
        "pl_avg": pl_avg,
        "speedup": speedup,
        "explain": explain_text,
        "pivot_pl": pivot_pl,
    }


if __name__ == "__main__":
    b = run_benchmark()
    print("=== TAPŞIRIQ 5: PANDAS vs POLARS LAZY API (M2026201231) ===")
    print(f"Eynilik təsdiqləndi (maksimum mütləq fərq): {b['max_diff']:.10f} AZN [OK]")
    print(f"pandas 3 ölçmə: {[round(x, 4) for x in b['pd_times']]} s -> orta: {b['pd_avg']:.4f} s")
    print(f"Polars 3 ölçmə: {[round(x, 4) for x in b['pl_times']]} s -> orta: {b['pl_avg']:.4f} s")
    print(f"Sürət fərqi:    Polars pandas-dan {b['speedup']:.2f}x daha sürətlidir")
    print("\n--- Polars Lazy Optimallaşdırılmış Plan (explain(optimized=True)) ---")
    print(b["explain"])
