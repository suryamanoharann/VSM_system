"""
tests/test_service_system.py

Covers TC-01 through TC-14 from the SRS Test Plan (Section 8).
Each test runs in its own temporary directory so the JSON data files
never touch the real project folder.
"""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import storage
import service_system
from service_system import VSMError


class VSMTestCase(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._old_cwd = os.getcwd()
        os.chdir(self._tmpdir.name)
        self.customers = storage.load_customers()
        self.vehicles = storage.load_vehicles()
        self.services_db = storage.load_services()

    def tearDown(self):
        os.chdir(self._old_cwd)
        self._tmpdir.cleanup()

    def _add_customer(self, name="Anil Kumar", phone="9000000001"):
        return service_system.add_customer(self.customers, name, phone)

    def _register_vehicle(self, customer_id, reg_no="KL07AB1234",
                           body_type="Sedan", brand_tier="Standard"):
        return service_system.register_vehicle(
            self.vehicles, self.customers, customer_id, reg_no, body_type, brand_tier
        )

    # TC-01: Add a new customer with a new phone number -> new Customer ID generated
    def test_tc01_add_new_customer(self):
        cust = self._add_customer()
        self.assertEqual(cust["customer_id"], "C001")

    # TC-02: Add a customer with an existing phone number -> linked, no duplicate ID
    def test_tc02_duplicate_phone_no_new_id(self):
        first = self._add_customer(name="Anil Kumar", phone="9000000001")
        second = service_system.add_customer(self.customers, "Anil K.", "9000000001")
        self.assertEqual(first["customer_id"], second["customer_id"])
        self.assertEqual(len(self.customers), 1)
    
    # Extra: a 1-letter series code (e.g. KL37A2565) is also a valid real-world format
    def test_one_letter_series_code_accepted(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"], reg_no="KL37A2565")
        self.assertEqual(vehicle["reg_no"], "KL37A2565")

    # TC-03: Register a vehicle with a valid registration number -> new Vehicle ID generated
    def test_tc03_valid_vehicle_registration(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        self.assertEqual(vehicle["vehicle_id"], "V001")

    # TC-04: Register a vehicle with a duplicate registration number -> rejected
    def test_tc04_duplicate_reg_no_rejected(self):
        cust = self._add_customer()
        self._register_vehicle(cust["customer_id"], reg_no="KL07AB1234")
        with self.assertRaises(VSMError):
            self._register_vehicle(cust["customer_id"], reg_no="KL07AB1234")

    # TC-05: Register a vehicle with an invalid registration number format -> rejected
    def test_tc05_invalid_reg_no_format_rejected(self):
        cust = self._add_customer()
        with self.assertRaises(VSMError):
            self._register_vehicle(cust["customer_id"], reg_no="NOT-A-REG-NO")

    # TC-06: Create a service request with one selected service -> correct cost
    def test_tc06_single_service_cost(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"], body_type="Sedan", brand_tier="Luxury")
        record = service_system.create_service_request(
            self.services_db, self.vehicles, vehicle["vehicle_id"],
            "Unusual noise while braking", ["Brake Service"]
        )
        # 1200 * 1.2 (Sedan) * 1.8 (Luxury) = 2592.00
        self.assertEqual(record["cost"], 2592.00)

    # TC-07: Create a service request with multiple services -> total = sum of individual costs
    def test_tc07_multiple_services_cost(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"], body_type="Hatchback", brand_tier="Standard")
        record = service_system.create_service_request(
            self.services_db, self.vehicles, vehicle["vehicle_id"],
            "General checkup", ["Oil Change", "Battery Check"]
        )
        # (500 * 1.0 * 1.0) + (300 * 1.0 * 1.0) = 800.00
        self.assertEqual(record["cost"], 800.00)

    # TC-08: Create a service request with no service selected -> rejected
    def test_tc08_no_service_selected_rejected(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        with self.assertRaises(VSMError):
            service_system.create_service_request(
                self.services_db, self.vehicles, vehicle["vehicle_id"], "Checkup", []
            )

    def _create_request(self, vehicle_id):
        return service_system.create_service_request(
            self.services_db, self.vehicles, vehicle_id, "Checkup", ["Oil Change"]
        )

    # TC-09: Update status from Pending to In Progress -> status updated
    def test_tc09_pending_to_in_progress(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        record = self._create_request(vehicle["vehicle_id"])
        updated = service_system.update_status(self.services_db, record["service_id"], "In Progress")
        self.assertEqual(updated["status"], "In Progress")

    # TC-10: Update status to On Hold without a remarks entry -> rejected
    def test_tc10_on_hold_without_remarks_rejected(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        record = self._create_request(vehicle["vehicle_id"])
        service_system.update_status(self.services_db, record["service_id"], "In Progress")
        with self.assertRaises(VSMError):
            service_system.update_status(self.services_db, record["service_id"], "On Hold", remarks="")

    # TC-11: Move status from On Hold back to In Progress -> status updated
    def test_tc11_on_hold_back_to_in_progress(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        record = self._create_request(vehicle["vehicle_id"])
        service_system.update_status(self.services_db, record["service_id"], "In Progress")
        service_system.update_status(self.services_db, record["service_id"], "On Hold", remarks="Awaiting parts")
        updated = service_system.update_status(self.services_db, record["service_id"], "In Progress")
        self.assertEqual(updated["status"], "In Progress")

    # TC-12: Update status to Cannot Be Repaired -> status updated, terminal
    def test_tc12_cannot_be_repaired_terminal(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        record = self._create_request(vehicle["vehicle_id"])
        service_system.update_status(self.services_db, record["service_id"], "In Progress")
        updated = service_system.update_status(
            self.services_db, record["service_id"], "Cannot Be Repaired", remarks="Frame damage beyond repair"
        )
        self.assertEqual(updated["status"], "Cannot Be Repaired")
        # Terminal: no further transitions allowed
        with self.assertRaises(VSMError):
            service_system.update_status(self.services_db, record["service_id"], "In Progress")

    # TC-13: View service history for a vehicle with past records -> all displayed
    def test_tc13_service_history(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        self._create_request(vehicle["vehicle_id"])
        self._create_request(vehicle["vehicle_id"])
        history = service_system.get_service_history(self.services_db, vehicle["vehicle_id"])
        self.assertEqual(len(history), 2)

    # TC-14: Close and reopen the application -> previously saved data still present
    def test_tc14_persistence_across_reload(self):
        cust = self._add_customer()
        self._register_vehicle(cust["customer_id"])
        reloaded_customers = storage.load_customers()
        reloaded_vehicles = storage.load_vehicles()
        self.assertIn("C001", reloaded_customers)
        self.assertIn("V001", reloaded_vehicles)

    # Extra: invalid status transition (Pending -> Completed directly) is rejected
    def test_pending_to_completed_directly_rejected(self):
        cust = self._add_customer()
        vehicle = self._register_vehicle(cust["customer_id"])
        record = self._create_request(vehicle["vehicle_id"])
        with self.assertRaises(VSMError):
            service_system.update_status(self.services_db, record["service_id"], "Completed")


if __name__ == "__main__":
    unittest.main()
