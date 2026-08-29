"""
service_system.py — Business Logic Layer

Implements every business rule from Section 3.1 of the SRS: ID generation,
duplicate checks, registration-number validation, cost calculation, and
status-transition rules. Raises VSMError with a plain-English message when
a rule is broken. Contains no input/output — main.py talks to the user.
"""

import re
import datetime

import storage

REG_NO_PATTERN = re.compile(r"^[A-Z]{2}\d{2}[A-Z]{1,2}\d{4}$")

BODY_TYPES = ["Hatchback", "Sedan", "SUV"]
BRAND_TIERS = ["Standard", "Luxury"]

BODY_TYPE_MULTIPLIER = {"Hatchback": 1.0, "Sedan": 1.2, "SUV": 1.6}
BRAND_TIER_MULTIPLIER = {"Standard": 1.0, "Luxury": 1.8}

SERVICE_BASE_PRICES = {
    "General Service": 800,
    "Oil Change": 500,
    "Brake Service": 1200,
    "Engine Service": 2500,
    "Battery Check": 300,
    "Tyre Service": 1000,
}
SERVICE_NAMES_IN_ORDER = list(SERVICE_BASE_PRICES.keys())

ACTIVE_STATUSES = {"Pending", "In Progress", "On Hold"}
TERMINAL_STATUSES = {"Completed", "Cannot Be Repaired"}

# Allowed status transitions (FR-7)
ALLOWED_TRANSITIONS = {
    "Pending": {"In Progress"},
    "In Progress": {"Completed", "On Hold", "Cannot Be Repaired"},
    "On Hold": {"In Progress"},
    "Completed": set(),
    "Cannot Be Repaired": set(),
}
STATUSES_REQUIRING_REMARKS = {"On Hold", "Cannot Be Repaired"}


class VSMError(Exception):
    """Raised for any rule violation; main.py should catch and print this."""
    pass


# ---------------------------------------------------------------------------
# Customers (FR-1, FR-2)
# ---------------------------------------------------------------------------

def find_customer_by_phone(customers: dict, phone: str):
    for cust in customers.values():
        if cust["phone"] == phone:
            return cust
    return None


def add_customer(customers: dict, name: str, phone: str) -> dict:
    """FR-1: add a customer, or return the existing one if phone matches."""
    if not name.strip():
        raise VSMError("Customer name cannot be empty.")
    if not phone.strip():
        raise VSMError("Phone number cannot be empty.")

    existing = find_customer_by_phone(customers, phone)
    if existing is not None:
        return existing  # caller can tell the user this customer already exists

    customer_id = storage.next_id("C", customers.keys())
    customer = {"customer_id": customer_id, "name": name, "phone": phone}
    customers[customer_id] = customer
    storage.save_customers(customers)
    return customer


def search_customer(customers: dict, key: str):
    """FR-2: search by Customer ID or phone number."""
    if key in customers:
        return customers[key]
    return find_customer_by_phone(customers, key)


# ---------------------------------------------------------------------------
# Vehicles (FR-3, FR-4)
# ---------------------------------------------------------------------------

def is_valid_reg_no(reg_no: str) -> bool:
    return bool(REG_NO_PATTERN.match(reg_no.strip().upper()))


def register_vehicle(vehicles: dict, customers: dict, customer_id: str,
                      reg_no: str, body_type: str, brand_tier: str) -> dict:
    """FR-3: register a vehicle under an existing customer."""
    if customer_id not in customers:
        raise VSMError("Customer ID not found.")

    reg_no = reg_no.strip().upper()
    if not is_valid_reg_no(reg_no):
        raise VSMError("Invalid registration number format. Expected format like KL07AB1234.")

    for v in vehicles.values():
        if v["reg_no"] == reg_no:
            raise VSMError("A vehicle with this registration number is already registered.")

    if body_type not in BODY_TYPES:
        raise VSMError(f"Body type must be one of: {', '.join(BODY_TYPES)}.")
    if brand_tier not in BRAND_TIERS:
        raise VSMError(f"Brand tier must be one of: {', '.join(BRAND_TIERS)}.")

    vehicle_id = storage.next_id("V", vehicles.keys())
    vehicle = {
        "vehicle_id": vehicle_id,
        "customer_id": customer_id,
        "reg_no": reg_no,
        "body_type": body_type,
        "brand_tier": brand_tier,
    }
    vehicles[vehicle_id] = vehicle
    storage.save_vehicles(vehicles)
    return vehicle


def search_vehicle(vehicles: dict, key: str):
    """FR-4: search by Vehicle ID or registration number."""
    if key in vehicles:
        return vehicles[key]
    key_upper = key.strip().upper()
    for v in vehicles.values():
        if v["reg_no"] == key_upper:
            return v
    return None


# ---------------------------------------------------------------------------
# Service requests (FR-5, FR-6, FR-7, FR-8, FR-9, FR-10)
# ---------------------------------------------------------------------------

def calculate_cost(selected_services, body_type: str, brand_tier: str) -> float:
    """FR-6: base price x body-type multiplier x brand-tier multiplier, summed."""
    body_mult = BODY_TYPE_MULTIPLIER[body_type]
    brand_mult = BRAND_TIER_MULTIPLIER[brand_tier]
    total = 0.0
    for service in selected_services:
        base_price = SERVICE_BASE_PRICES[service]
        total += base_price * body_mult * brand_mult
    return round(total, 2)


def create_service_request(services_db: dict, vehicles: dict, vehicle_id: str,
                            requirement: str, selected_services) -> dict:
    """FR-5: create a service request with an auto-calculated cost (FR-6)."""
    if vehicle_id not in vehicles:
        raise VSMError("Vehicle ID not found.")
    if not requirement.strip():
        raise VSMError("Service requirement cannot be empty.")
    if not selected_services:
        raise VSMError("At least one service must be selected.")

    for s in selected_services:
        if s not in SERVICE_BASE_PRICES:
            raise VSMError(f"Unknown service: {s}")

    vehicle = vehicles[vehicle_id]
    cost = calculate_cost(selected_services, vehicle["body_type"], vehicle["brand_tier"])

    service_id = storage.next_id("S", services_db.keys())
    record = {
        "service_id": service_id,
        "vehicle_id": vehicle_id,
        "requirement": requirement,
        "services": list(selected_services),
        "cost": cost,
        "status": "Pending",
        "remarks": "",
        "date_created": datetime.date.today().isoformat(),
    }
    services_db[service_id] = record
    storage.save_services(services_db)
    return record


def update_status(services_db: dict, service_id: str, new_status: str, remarks: str = "") -> dict:
    """FR-7: enforce the allowed status-transition graph and remarks requirement."""
    if service_id not in services_db:
        raise VSMError("Service ID not found.")

    record = services_db[service_id]
    current_status = record["status"]

    if new_status not in ALLOWED_TRANSITIONS:
        raise VSMError(f"Unknown status: {new_status}")

    if new_status not in ALLOWED_TRANSITIONS[current_status]:
        raise VSMError(f"Cannot move status from '{current_status}' to '{new_status}'.")

    if new_status in STATUSES_REQUIRING_REMARKS and not remarks.strip():
        raise VSMError(f"Remarks are required when setting status to '{new_status}'.")

    record["status"] = new_status
    record["remarks"] = remarks if new_status in STATUSES_REQUIRING_REMARKS else record.get("remarks", "")
    storage.save_services(services_db)
    return record


def get_current_service(services_db: dict, vehicle_id: str):
    """FR-8: the active (non-terminal) service request for a vehicle, if any."""
    candidates = [
        r for r in services_db.values()
        if r["vehicle_id"] == vehicle_id and r["status"] in ACTIVE_STATUSES
    ]
    if not candidates:
        return None
    # Most recently created active request
    return sorted(candidates, key=lambda r: r["date_created"])[-1]


def get_service_history(services_db: dict, vehicle_id: str):
    """FR-9: all service requests for a vehicle, oldest first."""
    records = [r for r in services_db.values() if r["vehicle_id"] == vehicle_id]
    return sorted(records, key=lambda r: r["date_created"])


def search_service(services_db: dict, key: str):
    """FR-10: search by Service ID or Vehicle ID (returns a list for vehicle matches)."""
    if key in services_db:
        return [services_db[key]]
    return [r for r in services_db.values() if r["vehicle_id"] == key]
