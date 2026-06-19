import httpx

from src.transform import OrderRow, top_articles_by_count


def build_message(target_date_label: str, rows: list[OrderRow]) -> str:
    total = len(rows)
    lines = [
        f"📦 Заказы WB за {target_date_label}",
        f"Всего: {total}",
        "",
    ]

    if not rows:
        lines.append("Заказов за вчера нет.")
        return "\n".join(lines)

    lines.append("Топ-3 артикула:")
    for idx, (article, count) in enumerate(top_articles_by_count(rows), start=1):
        lines.append(f"{idx}. {article} — {count} заказов")

    return "\n".join(lines)


def send_telegram_message(token: str, chat_id: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = httpx.post(
        url,
        json={"chat_id": chat_id, "text": text},
        timeout=30.0,
    )
    response.raise_for_status()
