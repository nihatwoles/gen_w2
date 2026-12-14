"""Tapşırıq 2: Çirkli datanın təmizlənməsi (6 keyfiyyət ölçüsü) və cleaning_log.csv yaradılması."""
import csv
import re
import unicodedata
from pathlib import Path
import pandas as pd

NUMERIC_SID = "2026201231"

# Şifahi müdafiə üçün təmizləmə qaydaları (istənilən qaydanı dəyişib yenidən icra etmək olar):
DROP_DUPLICATES = True
DROP_MISSING_AMOUNT = True
DROP_NEGATIVE_AMOUNT = True
DROP_FUTURE_DATES = True
MAX_VALID_DATE = "2026-12-31"
DROP_OUTLIERS = True
OUTLIER_THRESHOLD = 1000.0

CITY_MAP = {
    "bakı": "Bakı",
    "baku": "Bakı",
    "baki": "Bakı",
    "gəncə": "Gəncə",
    "gence": "Gəncə",
    "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt",
    "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran",
    "lankaran": "Lənkəran",
}


def normalize_city(val: str) -> str:
    s = unicodedata.normalize("NFC", str(val)).strip().lower()
    return CITY_MAP.get(s, val)


def normalize_phone(val: str) -> str:
    digits = re.sub(r"\D", "", str(val))
    if digits.startswith("994") and len(digits) == 12:
        op, num = digits[3:5], digits[5:]
    elif digits.startswith("0") and len(digits) == 10:
        op, num = digits[1:3], digits[3:]
    else:
        return str(val)
    return f"+994 {op} {num}"


def clean_datasets(base_dir: Path = Path(".")):
    orders = pd.read_csv(base_dir / f"orders_{NUMERIC_SID}.csv")
    customers = pd.read_json(base_dir / f"customers_{NUMERIC_SID}.jsonl", lines=True)
    logs = []
    stats = {
        "orders_raw_rows": len(orders),
        "customers_raw_rows": len(customers),
        "outlier_total_sum": 0.0,
    }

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

    # 3. Düzgünlük (Validity)
    if DROP_NEGATIVE_AMOUNT:
        b = len(orders)
        orders = orders[orders["amount"] >= 0].copy()
        logs.append(("orders_drop_negative_amount", b, len(orders), b - len(orders),
                     "Düzgünlük: mənfi məbləğli (amount < 0) etibarsız sifarişlər silindi"))

    raw_phone = customers["phone"].copy()
    customers["phone"] = customers["phone"].map(normalize_phone)
    changed_phone = int((raw_phone != customers["phone"]).sum())
    logs.append(("customers_phone_standardize", len(customers), len(customers), changed_phone,
                 "Düzgünlük/Ardıcıllıq: telefon nömrələri vahid '+994 XX XXXXXXX' formatına gətirildi"))

    # 4. Ardıcıllıq (Consistency)
    raw_city = customers["city"].copy()
    customers["city"] = customers["city"].map(normalize_city)
    changed_city = int((raw_city != customers["city"]).sum())
    logs.append(("customers_city_normalize", len(customers), len(customers), changed_city,
                 "Ardıcıllıq: şəhər adları Unicode NFC + trim + vahid Azərbaycan dili formasına gətirildi"))

    raw_status = orders["status"].copy()
    orders["status"] = orders["status"].str.strip().str.lower()
    changed_status = int((raw_status != orders["status"]).sum())
    logs.append(("orders_status_normalize", len(orders), len(orders), changed_status,
                 "Ardıcıllıq: status dəyərləri kiçik hərfə gətirildi ('Completed' -> 'completed')"))

    # 5. Vaxtında olma (Timeliness)
    orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y")
    if DROP_FUTURE_DATES:
        b = len(orders)
        orders = orders[orders["order_date"] <= pd.Timestamp(MAX_VALID_DATE)].copy()
        logs.append(("orders_drop_future_dates", b, len(orders), b - len(orders),
                     f"Vaxtında olma: {MAX_VALID_DATE} tarixindən sonrakı gələcək sifarişlər (15.03.2027) silindi"))

    # 6. Dəqiqlik (Accuracy) — 500x ekstremal outlier məbləğlər
    if DROP_OUTLIERS:
        b = len(orders)
        outlier_mask = orders["amount"] > OUTLIER_THRESHOLD
        stats["outlier_total_sum"] = float(orders.loc[outlier_mask, "amount"].sum())
        orders = orders[~outlier_mask].copy()
        logs.append(("orders_drop_extreme_outliers", b, len(orders), b - len(orders),
                     f"Dəqiqlik: 500x artım xətası göstərən ekstremal outlier məbləğlər (amount > {OUTLIER_THRESHOLD:.0f} AZN) silindi"))

    stats["orders_clean_rows"] = len(orders)
    stats["customers_clean_rows"] = len(customers)
    return orders, customers, logs, stats


def save_cleaning_log(logs, out_path: Path):
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"])
        w.writerows(logs)


if __name__ == "__main__":
    orders, customers, logs, stats = clean_datasets()
    save_cleaning_log(logs, Path("cleaning_log.csv"))
    print(f"=== TAPŞIRIQ 2: TƏMİZLƏMƏ JURNALI (M2026201231 / seed={NUMERIC_SID}) ===")
    print(f"Customers: {stats['customers_raw_rows']} -> {stats['customers_clean_rows']}")
    print(f"Orders:    {stats['orders_raw_rows']} -> {stats['orders_clean_rows']}")
    print(f"Silinən ekstremal outlier cəmi: {stats['outlier_total_sum']:,.2f} AZN\n")
    df_log = pd.DataFrame(logs, columns=["addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"])
    pd.set_option("display.width", 160)
    pd.set_option("display.max_colwidth", 72)
    print(df_log.to_string(index=False))
