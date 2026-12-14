"""Bütün Həftə 2 addımlarını ardıcıl icra edən əsas skript."""
from pathlib import Path
from src.explore import run_exploration
from src.merge_and_analyze import run_merge_and_analytics
from src.polars_benchmark import run_benchmark


def main():
    base = Path(".")
    run_exploration(base)
    print("\n" + "=" * 72 + "\n")
    res = run_merge_and_analytics(base, save_log=True)
    print(f"cleaning_log.csv yeniləndi ({len(res['logs'])} addım).")
    print(f"Yekun birləşdirilmiş sətir sayı: {res['matched_rows']} (completed: {res['completed_rows']})")
    print("\n" + "=" * 72 + "\n")
    bench = run_benchmark(base, runs=3)
    print(f"pandas orta: {bench['pd_avg']:.4f}s | Polars orta: {bench['pl_avg']:.4f}s | Speedup: {bench['speedup']:.2f}x")
    print(f"Eynilik yoxlaması (max diff): {bench['max_diff']:.10f}")


if __name__ == "__main__":
    main()
