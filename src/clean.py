"""Tapşırıq 2: Çirkli datanın təmizlənməsi və cleaning_log.csv yaradılması."""
import csv
from pathlib import Path
import pandas as pd

NUMERIC_SID = "2026201231"
DROP_DUPLICATES = True
DROP_MISSING_AMOUNT = True


def clean_datasets(base_dir: Path = Path(".")):
    orders = pd.read_csv(base_dir / f"orders_{NUMERIC_SID}.csv")
    customers = pd.read_json(base_dir / f"customers_{NUMERIC_SID}.jsonl", lines=True)
    logs = []

    # 1. Unikallıq (Uniqueness)
    if DROP_DUPLICATES:
        b = len(customers)
        customers = customers.drop_duplicates(subset=["customer_id"], keep="first").copy()
        logs.append(("customers_deduplicate", b, len(customers), b - len(customers),
                     "Unikallıq: eyni customer_id-li dublikat müştəri sətirləri silindi"))

        b = len(orders)
        orders = orders.drop_duplicates().copy()
        logs.append(("orders_deduplicate", b, len(orders), b - len(orders),
                     "Unikallıq: tam eyni dublikat sifariş sətirləri silindi"))

    # 2. Tamlıq (Completeness)
    missing_email = int(customers["email"].isna().sum())
    logs.append(("customers_email_check", len(customers), len(customers), missing_email,
                 "Tamlıq: boş email dəyərləri aşkarlandı; gəlir analitikasına təsir etmədiyi üçün sətirlər saxlanıldı"))

    if DROP_MISSING_AMOUNT:
        b = len(orders)
        orders = orders[orders["amount"].notna()].copy()
        logs.append(("orders_drop_missing_amount", b, len(orders), b - len(orders),
                     "Tamlıq: məbləği boş ('N/A') olan sifarişlər gəlir təhrifinin qarşısını almaq üçün silindi"))

    return orders, customers, logs


def save_cleaning_log(logs, out_path: Path):
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"])
        w.writerows(logs)


if __name__ == "__main__":
    _, _, logs = clean_datasets()
    save_cleaning_log(logs, Path("cleaning_log.csv"))
    print(f"Təmizləmə jurnalı yazıldı ({len(logs)} addım).")
