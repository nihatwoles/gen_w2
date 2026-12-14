"""Tapşırıq 3 & 4: Birləşdirmə (validate, indicator) və analitik cədvəllər."""
from pathlib import Path
import pandas as pd
from src.clean import clean_datasets, save_cleaning_log, normalize_city, NUMERIC_SID


def run_merge_and_analytics(base_dir: Path = Path("."), save_log: bool = True):
    orders, customers, logs, stats = clean_datasets(base_dir)

    # Tapşırıq 3: Birləşdirmə (validate="many_to_one", indicator=True)
    merged = orders.merge(
        customers,
        on="customer_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )
    merge_counts = merged["_merge"].value_counts().to_dict()
    unmatched_count = int((merged["_merge"] == "left_only").sum())
    unmatched_completed_rev = float(
        merged.loc[(merged["_merge"] == "left_only") & (merged["status"] == "completed"), "amount"].sum()
    )

    b = len(merged)
    matched = merged[merged["_merge"] == "both"].drop(columns=["_merge"]).copy()
    logs.append((
        "orders_drop_orphan_customers",
        b,
        len(matched),
        unmatched_count,
        "Dəqiqlik/Birləşdirmə: customers cədvəlində tapılmayan müştəri ID-li sifarişlər şəhər analitikasından çıxarıldı",
    ))

    if save_log:
        save_cleaning_log(logs, base_dir / "cleaning_log.csv")

    # Tapşırıq 4(a): Şəhər x ay gəlir pivot cədvəli (yalnız tamamlanmış sifarişlər)
    completed = matched[matched["status"] == "completed"].copy()
    completed["month"] = completed["order_date"].dt.month
    pivot = (
        completed.pivot_table(index="city", columns="month", values="amount", aggfunc="sum", fill_value=0.0)
        .sort_index()
        .reindex(columns=list(range(1, 13)))
    )

    # Tapşırıq 4(b): Müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianası
    def median_gap_days(df_in: pd.DataFrame):
        df_s = df_in.sort_values(["customer_id", "order_date", "order_id"]).copy()
        df_s["order_rank"] = df_s.groupby("customer_id").cumcount() + 1
        first_two = df_s[df_s["order_rank"].isin([1, 2])]
        piv_d = first_two.pivot(index="customer_id", columns="order_rank", values="order_date").dropna()
        gaps = (piv_d[2] - piv_d[1]).dt.days
        return int(len(gaps)), float(gaps.median()), float(gaps.mean())

    n_all, med_all, mean_all = median_gap_days(matched)
    n_comp, med_comp, mean_comp = median_gap_days(completed)

    # Tapşırıq 4(c): Gəlirin ən çox olduğu ay və şəhər
    month_totals = pivot.sum(axis=0)
    city_totals = pivot.sum(axis=1)
    top_month = int(month_totals.idxmax())
    top_month_rev = float(month_totals.max())
    top_city = str(city_totals.idxmax())
    top_city_rev = float(city_totals.max())
    stacked = pivot.stack()
    top_cell = stacked.idxmax()
    top_cell_rev = float(stacked.max())

    # Maraqlı sual: dublikat müştəri sətirləri silinməsəydi gəlir necə dəyişərdi?
    cust_raw = pd.read_json(base_dir / f"customers_{NUMERIC_SID}.jsonl", lines=True)
    cust_raw["city"] = cust_raw["city"].map(normalize_city)
    merged_dup = orders.merge(cust_raw, on="customer_id", how="inner")
    rev_clean = float(completed["amount"].sum())
    rev_dup = float(merged_dup.loc[merged_dup["status"] == "completed", "amount"].sum())
    dup_extra_rows = int(len(merged_dup[merged_dup["status"] == "completed"]) - len(completed))

    return {
        "stats": stats,
        "logs": logs,
        "merge_counts": merge_counts,
        "unmatched_count": unmatched_count,
        "unmatched_completed_rev": unmatched_completed_rev,
        "matched_rows": len(matched),
        "completed_rows": len(completed),
        "pivot": pivot,
        "median_gap_all": (n_all, med_all, mean_all),
        "median_gap_completed": (n_comp, med_comp, mean_comp),
        "top_month": (top_month, top_month_rev),
        "top_city": (top_city, top_city_rev),
        "top_cell": (top_cell[0], int(top_cell[1]), top_cell_rev),
        "city_totals": city_totals.to_dict(),
        "month_totals": {int(k): float(v) for k, v in month_totals.to_dict().items()},
        "dup_impact": {
            "rev_clean": rev_clean,
            "rev_dup": rev_dup,
            "diff": rev_dup - rev_clean,
            "pct": (rev_dup / rev_clean - 1.0) * 100.0,
            "extra_rows": dup_extra_rows,
        },
    }


if __name__ == "__main__":
    res = run_merge_and_analytics()
    print(f"=== TAPŞIRIQ 3 & 4: BİRLƏŞDİRMƏ VƏ ANALİTİKA (M2026201231) ===")
    print(f"Merge indicator nəticələri: both={res['matched_rows']}, left_only={res['unmatched_count']}")
    print(f"Müştərisi tapılmayan tamamlanmış sifariş gəliri: {res['unmatched_completed_rev']:,.2f} AZN")
    print(f"Yekun təmiz birləşdirilmiş sətir sayı: {res['matched_rows']} (tamamlanmış: {res['completed_rows']})")

    print("\n--- 4(a) Şəhər × Ay Gəlir Pivot Cədvəli (AZN, yalnız completed) ---")
    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 15)
    print(res["pivot"].round(2).to_string())

    n_all, med_all, mean_all = res["median_gap_all"]
    n_comp, med_comp, mean_comp = res["median_gap_completed"]
    print(f"\n--- 4(b) 1-ci və 2-ci Sifariş Arasındakı Günlərin Medianası ---")
    print(f"Bütün təmiz sifarişlər:      n={n_all}, mediana={med_all:.1f} gün (orta={mean_all:.2f} gün)")
    print(f"Yalnız completed sifarişlər: n={n_comp}, mediana={med_comp:.1f} gün (orta={mean_comp:.2f} gün)")

    print(f"\n--- 4(c) Ən Yüksək Gəlir ---")
    print(f"Ən yüksək gəlirli ay:    {res['top_month'][0]}-ci ay ({res['top_month'][1]:,.2f} AZN)")
    print(f"Ən yüksək gəlirli şəhər: {res['top_city'][0]} ({res['top_city'][1]:,.2f} AZN)")
    print(f"Ən yüksək şəhər × ay:    {res['top_cell'][0]}, {res['top_cell'][1]}-ci ay ({res['top_cell'][2]:,.2f} AZN)")

    di = res["dup_impact"]
    print(f"\n--- Maraqlı Sual: Müştəri Dublikatının Gəlirə Təsiri ---")
    print(f"Təmiz gəlir: {di['rev_clean']:,.2f} AZN | Dublikatlı gəlir: {di['rev_dup']:,.2f} AZN")
    print(f"Süni artım:  +{di['diff']:,.2f} AZN (+{di['pct']:.2f}%, +{di['extra_rows']} əlavə sətir)")
