from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class OrderRow:
    order_date: date
    article: str
    product_name: str
    status: str
    price: str

    def to_list(self) -> list[str]:
        return [
            self.order_date.strftime("%d-%m-%Y"),
            self.article,
            self.product_name,
            self.status,
            self.price,
        ]


CSV_HEADERS = ["order_date", "article", "product_name", "status", "price"]


def _parse_order_date(raw_date: str) -> date:
    dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
    return dt.date()


def _format_price(raw: dict) -> str:
    price = raw.get("finishedPrice") or raw.get("priceWithDisc") or 0
    return f"{float(price):.2f}".replace(".", ",")


def _format_status(raw: dict) -> str:
    return "Отменён" if raw.get("isCancel") else "Активен"


def transform_orders(raw_orders: list[dict]) -> list[OrderRow]:
    rows: list[OrderRow] = []
    for item in raw_orders:
        rows.append(
            OrderRow(
                order_date=_parse_order_date(item["date"]),
                article=str(item.get("supplierArticle", "")),
                product_name=str(item.get("subject", "")),
                status=_format_status(item),
                price=_format_price(item),
            )
        )
    return rows


def top_articles_by_count(rows: list[OrderRow], limit: int = 3) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row.article] = counts.get(row.article, 0) + 1
    return sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:limit]
