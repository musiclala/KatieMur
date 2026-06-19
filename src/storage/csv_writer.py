import csv
from pathlib import Path

from src.transform import CSV_HEADERS, OrderRow


def write_orders_csv(rows: list[OrderRow], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
        for row in rows:
            writer.writerow(row.to_list())
