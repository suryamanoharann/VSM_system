"""
storage.py — Storage Layer

Only module that touches the file system. Reads/writes
customers.json, vehicles.json, and services.json, and generates
sequential unique IDs (C001, V001, S001, ...).
"""

import json
import os

CUSTOMERS_FILE = "customers.json"
VEHICLES_FILE = "vehicles.json"
SERVICES_FILE = "services.json"


def _load(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, "r") as f:
        return json.load(f)


def _save(path: str, data: dict) -> None:
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load_customers() -> dict:
    return _load(CUSTOMERS_FILE)


def save_customers(data: dict) -> None:
    _save(CUSTOMERS_FILE, data)


def load_vehicles() -> dict:
    return _load(VEHICLES_FILE)


def save_vehicles(data: dict) -> None:
    _save(VEHICLES_FILE, data)


def load_services() -> dict:
    return _load(SERVICES_FILE)


def save_services(data: dict) -> None:
    _save(SERVICES_FILE, data)


def next_id(prefix: str, existing_ids) -> str:
    """
    Generate the next sequential ID for a given prefix (e.g. 'C', 'V', 'S').
    Looks at existing IDs like 'C001', 'C002' and returns 'C003' — IDs are
    never reused, even if earlier records could theoretically be removed
    in a future version (out of scope here, per the SRS assumptions).
    """
    numbers = []
    for existing in existing_ids:
        if existing.startswith(prefix):
            suffix = existing[len(prefix):]
            if suffix.isdigit():
                numbers.append(int(suffix))
    next_number = (max(numbers) + 1) if numbers else 1
    return f"{prefix}{next_number:03d}"
