import time
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import httpx

WB_API_BASE = "https://statistics-api.wildberries.ru"
MOSCOW_TZ = ZoneInfo("Europe/Moscow")
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 60


def get_yesterday_moscow() -> date:
    return (datetime.now(MOSCOW_TZ) - timedelta(days=1)).date()


def fetch_orders_for_date(token: str, target_date: date) -> list[dict]:
    url = f"{WB_API_BASE}/api/v1/supplier/orders"
    params = {
        "dateFrom": target_date.isoformat(),
        "flag": 1,
    }
    headers = {"Authorization": token}

    for attempt in range(1, MAX_RETRIES + 1):
        response = httpx.get(url, params=params, headers=headers, timeout=60.0)

        if response.status_code == 429 and attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY_SECONDS)
            continue

        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            raise ValueError(f"Unexpected API response type: {type(data)}")
        return data

    raise RuntimeError("Failed to fetch orders after retries")
