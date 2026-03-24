"""
Shared utilities for foodsafetykorea.go.kr API access.

Provides: URL construction, API key resolution, row extraction,
total-count discovery, page-range calculation, and fetch-with-retry.
"""
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://openapi.foodsafetykorea.go.kr/api"


def get_api_key() -> str:
    """Return the API key from env, defaulting to 'sample'."""
    return os.environ.get("FOOD_SAFETY_API_KEY", "sample")


def build_api_url(
    service_id: str,
    start_idx: int,
    end_idx: int,
    api_key: str | None = None,
) -> str:
    """Construct a foodsafetykorea.go.kr API URL.

    Args:
        service_id: API service identifier (e.g. 'I2710', 'I0030')
        start_idx:  First record index (1-based)
        end_idx:    Last record index (inclusive)
        api_key:    Override key; if None, reads from env via get_api_key()

    Returns:
        Full URL string ready for GET request.
    """
    key = api_key if api_key is not None else get_api_key()
    return f"{BASE_URL}/{key}/{service_id}/json/{start_idx}/{end_idx}"


def fetch_raw(url: str) -> dict:
    """GET a URL and return the parsed JSON response."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def extract_rows(data: dict, service_id: str) -> list[dict]:
    """Extract the row list from a parsed API response dict.

    Raises ValueError if the response contains an error code.
    Returns an empty list if total_count is '0' or 'row' is absent.
    """
    service_data = data.get(service_id, {})
    result = service_data.get("RESULT", {})
    code = result.get("CODE", "")

    if code.startswith("ERROR"):
        raise ValueError(f"API error {code}: {result.get('MSG', '')}")

    return service_data.get("row", [])


def get_total_count(service_id: str, api_key: str | None = None) -> int:
    """Fetch one record to discover the total_count for a service."""
    url = build_api_url(service_id, 1, 1, api_key=api_key)
    data = fetch_raw(url)
    service_data = data.get(service_id, {})
    result = service_data.get("RESULT", {})
    code = result.get("CODE", "")
    if code.startswith("ERROR"):
        raise ValueError(f"API error {code}: {result.get('MSG', '')}")
    return int(service_data.get("total_count", 0))


def calculate_pages(total_count: int, page_size: int = 1000) -> list[tuple[int, int]]:
    """Return a list of (start_idx, end_idx) tuples covering all records.

    Examples:
        calculate_pages(3000, 1000) → [(1, 1000), (1001, 2000), (2001, 3000)]
        calculate_pages(44642, 1000) → 45 tuples, last = (44001, 44642)
        calculate_pages(0, 1000) → []
    """
    if total_count <= 0:
        return []
    pages = []
    start = 1
    while start <= total_count:
        end = min(start + page_size - 1, total_count)
        pages.append((start, end))
        start = end + 1
    return pages


def fetch_page(
    service_id: str,
    start_idx: int,
    end_idx: int,
    api_key: str | None = None,
    max_retries: int = 4,
    base_delay: float = 2.0,
) -> list[dict]:
    """Fetch one page of records with exponential-backoff retry.

    Retries on requests.exceptions.ConnectionError and Timeout.
    Raises the last exception if all retries are exhausted.
    """
    url = build_api_url(service_id, start_idx, end_idx, api_key=api_key)
    last_exc: Exception | None = None
    for attempt in range(max_retries):
        try:
            data = fetch_raw(url)
            return extract_rows(data, service_id)
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as exc:
            last_exc = exc
            if attempt < max_retries - 1:
                time.sleep(base_delay * (2 ** attempt))
    raise last_exc
