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
