"""Tapşırıq 1: İlkin data tanıma (Exploration)."""
import io
import unicodedata
from pathlib import Path
import pandas as pd

STUDENT_ID = "M2026201231"
NUMERIC_SID = "2026201231"


def run_exploration(base_dir: Path = Path(".")) -> dict:
    orders_path = base_dir / f"orders_{NUMERIC_SID}.csv"
    customers_path = base_dir / f"customers_{NUMERIC_SID}.jsonl"

    orders = pd.read_csv(orders_path)
    customers = pd.read_json(customers_path, lines=True)

    print(f"=== TAPŞIRIQ 1: İLKİN TANIMA ({STUDENT_ID} / seed={NUMERIC_SID}) ===")
    print(f"\n[orders_{NUMERIC_SID}.csv] shape: {orders.shape}")
    buf = io.StringIO()
    orders.info(buf=buf)
    print(buf.getvalue().strip())
    print("\norders.isna().sum():")
    print(orders.isna().sum().to_string())
    print("\norders['status'].value_counts():")
    print(orders["status"].value_counts(dropna=False).to_string())

    print(f"\n[customers_{NUMERIC_SID}.jsonl] shape: {customers.shape}")
    buf2 = io.StringIO()
    customers.info(buf=buf2)
    print(buf2.getvalue().strip())
    print("\ncustomers.isna().sum():")
    print(customers.isna().sum().to_string())
    print("\ncustomers['city'].value_counts():")
    print(customers["city"].value_counts(dropna=False).to_string())

    print("\n--- Maraqlı məsləhət #1: orders.sample(15, random_state=1) ---")
    print(orders.sample(15, random_state=1).to_string())

    print("\n--- Maraqlı məsləhət #2: Unicode NFC və UTF-8 bayt yoxlaması (city) ---")
    for c in sorted(customers["city"].unique()):
        nfc = unicodedata.normalize("NFC", c)
        print(f"  {c!r:<12} | len={len(c)} | utf8_bytes={len(c.encode('utf-8'))} | NFC={c == nfc}")

    return {
        "orders_shape": orders.shape,
        "customers_shape": customers.shape,
        "orders_na": orders.isna().sum().to_dict(),
        "customers_na": customers.isna().sum().to_dict(),
        "status_counts": orders["status"].value_counts().to_dict(),
        "city_counts": customers["city"].value_counts().to_dict(),
    }


if __name__ == "__main__":
    run_exploration()
