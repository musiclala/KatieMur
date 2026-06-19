import clickhouse_connect

from src.config import Settings
from src.transform import OrderRow

INIT_SQL = """
CREATE DATABASE IF NOT EXISTS wb;

CREATE TABLE IF NOT EXISTS wb.orders (
    order_date Date,
    article String,
    product_name String,
    status String,
    price Decimal(12, 2),
    loaded_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(order_date)
ORDER BY (order_date, article);
"""


def get_client(settings: Settings):
    return clickhouse_connect.get_client(
        host=settings.clickhouse_host,
        port=settings.clickhouse_port,
        username=settings.clickhouse_user,
        password=settings.clickhouse_password,
        database=settings.clickhouse_database,
    )


def ensure_schema(settings: Settings) -> None:
    client = clickhouse_connect.get_client(
        host=settings.clickhouse_host,
        port=settings.clickhouse_port,
        username=settings.clickhouse_user,
        password=settings.clickhouse_password,
    )
    for statement in INIT_SQL.strip().split(";"):
        statement = statement.strip()
        if statement:
            client.command(statement)


def check_connection(settings: Settings) -> None:
    ensure_schema(settings)


def insert_orders(settings: Settings, rows: list[OrderRow]) -> None:
    if not rows:
        return

    client = get_client(settings)
    data = [
        [
            row.order_date,
            row.article,
            row.product_name,
            row.status,
            float(row.price.replace(",", ".")),
        ]
        for row in rows
    ]
    client.insert(
        "orders",
        data,
        column_names=["order_date", "article", "product_name", "status", "price"],
    )
