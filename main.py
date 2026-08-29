"""
main.py — Presentation Layer

Displays menus, reads user input, shows results/errors. Contains no
business rules itself — every rule lives in service_system.py.
"""

import storage
import service_system
from service_system import VSMError

BANNER = "=" * 52


def print_main_menu():
    print(BANNER)
    print("1. Add Customer          6. Update Service Status")
    print("2. Search Customer       7. View Current Service")
    print("3. Register Vehicle      8. View Service History")
    print("4. Search Vehicle        9. Exit")
    print("5. Create Service Request")


def handle_add_customer(customers: dict):
    name = input("Enter Customer Name: ").strip()
    phone = input("Enter Phone Number: ").strip()
    try:
        existing = service_system.find_customer_by_phone(customers, phone)
        customer = service_system.add_customer(customers, name, phone)
        if existing is not None:
            print(f"This phone number is already registered. Existing Customer ID: {customer['customer_id']}")
        else:
            print(f"Customer added successfully. Customer ID: {customer['customer_id']}")
    except VSMError as e:
        print(f"Error: {e}")


def handle_search_customer(customers: dict):
    key = input("Enter Customer ID or Phone Number: ").strip()
    result = service_system.search_customer(customers, key)
    if result is None:
        print("No matching customer found.")
        return
    print(f"Customer ID: {result['customer_id']}")
    print(f"Name: {result['name']}")
    print(f"Phone: {result['phone']}")


def handle_register_vehicle(vehicles: dict, customers: dict):
    customer_id = input("Enter Customer ID: ").strip()
    reg_no = input("Enter Vehicle Registration No.: ").strip()
    body_choice = input("Select Body Type (1-Hatchback 2-Sedan 3-SUV): ").strip()
    tier_choice = input("Select Brand Tier (1-Standard 2-Luxury): ").strip()

    body_map = {"1": "Hatchback", "2": "Sedan", "3": "SUV"}
    tier_map = {"1": "Standard", "2": "Luxury"}
    body_type = body_map.get(body_choice)
    brand_tier = tier_map.get(tier_choice)

    if body_type is None or brand_tier is None:
        print("Error: Please choose a valid body type and brand tier option.")
        return

    try:
        vehicle = service_system.register_vehicle(
            vehicles, customers, customer_id, reg_no, body_type, brand_tier
        )
        print(f"Vehicle registered successfully. Vehicle ID: {vehicle['vehicle_id']}")
    except VSMError as e:
        print(f"Error: {e}")


def handle_search_vehicle(vehicles: dict):
    key = input("Enter Vehicle ID or Registration No.: ").strip()
    result = service_system.search_vehicle(vehicles, key)
    if result is None:
        print("No matching vehicle found.")
        return
    print(f"Vehicle ID: {result['vehicle_id']}")
    print(f"Customer ID: {result['customer_id']}")
    print(f"Registration No.: {result['reg_no']}")
    print(f"Body Type: {result['body_type']}")
    print(f"Brand Tier: {result['brand_tier']}")


def _print_service_menu():
    names = service_system.SERVICE_NAMES_IN_ORDER
    line1 = "  ".join(f"{i+1}-{name}" for i, name in enumerate(names[:3]))
    line2 = "  ".join(f"{i+4}-{name}" for i, name in enumerate(names[3:]))
    print("Select Services (comma-separated):")
    print(line1)
    print(line2)


def handle_create_service_request(services_db: dict, vehicles: dict):
    vehicle_id = input("Enter Vehicle ID: ").strip()
    requirement = input("Enter Service Requirement: ").strip()
    _print_service_menu()
    choice_line = input("> ").strip()

    names = service_system.SERVICE_NAMES_IN_ORDER
    selected = []
    for token in choice_line.split(","):
        token = token.strip()
        if not token.isdigit():
            continue
        idx = int(token) - 1
        if 0 <= idx < len(names):
            selected.append(names[idx])

    try:
        record = service_system.create_service_request(
            services_db, vehicles, vehicle_id, requirement, selected
        )
        print(f"Service Request created. Service ID: {record['service_id']}")
        print(f"Estimated Cost: Rs. {record['cost']:.2f}")
        print(f"Status: {record['status']}")
    except VSMError as e:
        print(f"Error: {e}")


def handle_update_status(services_db: dict):
    service_id = input("Enter Service ID: ").strip()
    print("Statuses: 1-In Progress 2-On Hold 3-Completed 4-Cannot Be Repaired")
    choice = input("Select new status: ").strip()
    status_map = {
        "1": "In Progress",
        "2": "On Hold",
        "3": "Completed",
        "4": "Cannot Be Repaired",
    }
    new_status = status_map.get(choice)
    if new_status is None:
        print("Error: Please choose a valid status option.")
        return

    remarks = ""
    if new_status in service_system.STATUSES_REQUIRING_REMARKS:
        remarks = input("Enter remarks (required for this status): ").strip()

    try:
        record = service_system.update_status(services_db, service_id, new_status, remarks)
        print(f"Status updated to: {record['status']}")
    except VSMError as e:
        print(f"Error: {e}")


def handle_view_current_service(services_db: dict):
    vehicle_id = input("Enter Vehicle ID: ").strip()
    record = service_system.get_current_service(services_db, vehicle_id)
    if record is None:
        print("No active service request for this vehicle.")
        return
    _print_service_record(record)


def handle_view_service_history(services_db: dict):
    vehicle_id = input("Enter Vehicle ID: ").strip()
    records = service_system.get_service_history(services_db, vehicle_id)
    if not records:
        print("No service history for this vehicle.")
        return
    for record in records:
        _print_service_record(record)
        print("-" * 40)


def _print_service_record(record: dict):
    print(f"Service ID: {record['service_id']}")
    print(f"Date: {record['date_created']}")
    print(f"Requirement: {record['requirement']}")
    print(f"Services: {', '.join(record['services'])}")
    print(f"Cost: Rs. {record['cost']:.2f}")
    print(f"Status: {record['status']}")
    if record["remarks"]:
        print(f"Remarks: {record['remarks']}")


def main():
    customers = storage.load_customers()
    vehicles = storage.load_vehicles()
    services_db = storage.load_services()

    print(BANNER)
    print("WELCOME TO VSM_system")
    print(BANNER)

    while True:
        print_main_menu()
        choice = input("Choose an option (1-9): ").strip()

        if choice == "1":
            handle_add_customer(customers)
        elif choice == "2":
            handle_search_customer(customers)
        elif choice == "3":
            handle_register_vehicle(vehicles, customers)
        elif choice == "4":
            handle_search_vehicle(vehicles)
        elif choice == "5":
            handle_create_service_request(services_db, vehicles)
        elif choice == "6":
            handle_update_status(services_db)
        elif choice == "7":
            handle_view_current_service(services_db)
        elif choice == "8":
            handle_view_service_history(services_db)
        elif choice == "9":
            print("Saving data and exiting. Goodbye!")
            break
        else:
            print("Invalid option. Please choose 1-9.")


if __name__ == "__main__":
    main()
