from datetime import date

from src.config import DATA_DIR, Settings
from src.storage.clickhouse import check_connection, insert_orders
from src.storage.csv_writer import write_orders_csv
from src.telegram_notifier import build_message, send_telegram_message
from src.transform import transform_orders
from src.wb_client import fetch_orders_for_date, get_yesterday_moscow


def run(target_date: date | None = None) -> None:
    settings = Settings.from_env()
    order_date = target_date or get_yesterday_moscow()

    print(f"Checking ClickHouse connection...")
    check_connection(settings)

    print(f"Fetching orders for {order_date.isoformat()}...")
    raw_orders = fetch_orders_for_date(settings.wb_api_token, order_date)
    rows = transform_orders(raw_orders)

    csv_path = DATA_DIR / f"orders_{order_date.isoformat()}.csv"
    print(f"Writing {len(rows)} rows to {csv_path}...")
    write_orders_csv(rows, csv_path)

    print("Inserting into ClickHouse...")
    insert_orders(settings, rows)

    date_label = order_date.strftime("%d.%m.%Y")
    message = build_message(date_label, rows)
    print("Sending Telegram notification...")
    send_telegram_message(
        settings.telegram_bot_token,
        settings.telegram_chat_id,
        message,
    )
    print("Done.")


if __name__ == "__main__":
    run()
