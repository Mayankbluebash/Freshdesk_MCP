"""
client.py
HTTP client for interacting with the Freshdesk API.
Supports GET, POST, PUT, and DELETE requests with automatic authentication.
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
_raw_api_key = os.getenv("FRESHDESK_API_KEY")
_raw_base = os.getenv("BASE_URL")

# Strip optional surrounding quotes that might exist in the .env values
def _strip_quotes(s: str | None) -> str | None:
    if s is None:
        return None
    s = s.strip()
    if (s.startswith(('"', "'")) and s.endswith(('"', "'"))) or s.startswith(('"', "'")):
        s = s.strip('"').strip("'")
    return s

FRESHDESK_API_KEY = _strip_quotes(_raw_api_key)
BASE_URL = _strip_quotes(_raw_base)

if not FRESHDESK_API_KEY or not BASE_URL:
    raise ValueError("Missing BASE_URL or FRESHDESK_API_KEY in .env file")

# Normalize BASE_URL (remove trailing slash so endpoints concatenate predictably)
BASE_URL = BASE_URL.rstrip('/')


def _handle_response(response):
    """Normalize Freshdesk API responses."""
    try:
        response.raise_for_status()
        if response.text.strip():
            return response.json()
        return {}
    except requests.exceptions.RequestException as e:
        # response may not always be present/complete; guard access
        status = None
        details = None
        url = None
        try:
            status = getattr(response, 'status_code', None)
            details = getattr(response, 'text', None)
            url = getattr(response, 'url', None)
        except Exception:
            details = None

        return {
            "error": str(e),
            "status_code": status,
            "url": url,
            "details": details,
        }


def get(endpoint: str, params=None):
    """GET request to Freshdesk API."""
    url = f"{BASE_URL}{endpoint}"
    response = requests.get(url, auth=(FRESHDESK_API_KEY, "X"), params=params)
    return _handle_response(response)


def get_all(endpoint: str, params=None):
    """GET (paginated) request to fetch all items from Freshdesk."""
    all_data = []
    page = 1
    while True:
        url = f"{BASE_URL}{endpoint}"
        query = params.copy() if params else {}
        query["page"] = page
        response = requests.get(url, auth=(FRESHDESK_API_KEY, "X"), params=query)
        data = _handle_response(response)

        if isinstance(data, dict) and "error" in data:
            return data

        if not data:
            break
        all_data.extend(data)
        if len(data) < query.get("per_page", 30):
            break
        page += 1

    return all_data


def post(endpoint: str, payload: dict):
    """POST request to Freshdesk API."""
    url = f"{BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, auth=(FRESHDESK_API_KEY, "X"), json=payload, headers=headers)
    return _handle_response(response)


def put(endpoint: str, payload: dict):
    """PUT request to Freshdesk API."""
    url = f"{BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    response = requests.put(url, auth=(FRESHDESK_API_KEY, "X"), json=payload, headers=headers)
    return _handle_response(response)


def delete(endpoint: str):
    """DELETE request to Freshdesk API."""
    url = f"{BASE_URL}{endpoint}"
    response = requests.delete(url, auth=(FRESHDESK_API_KEY, "X"))
    return _handle_response(response)
