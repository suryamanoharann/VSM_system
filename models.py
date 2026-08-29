"""
models.py — Data Model Layer

Defines the Customer, Vehicle, and Service Request data structures.
No business rules live here — this file only describes the shape of
the data, matching Section 4 of the SRS.
"""


class Customer:
    def __init__(self, customer_id, name, phone):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone

    def to_dict(self):
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "phone": self.phone,
        }

    @staticmethod
    def from_dict(d):
        return Customer(d["customer_id"], d["name"], d["phone"])


class Vehicle:
    def __init__(self, vehicle_id, customer_id, reg_no, body_type, brand_tier):
        self.vehicle_id = vehicle_id
        self.customer_id = customer_id
        self.reg_no = reg_no
        self.body_type = body_type
        self.brand_tier = brand_tier

    def to_dict(self):
        return {
            "vehicle_id": self.vehicle_id,
            "customer_id": self.customer_id,
            "reg_no": self.reg_no,
            "body_type": self.body_type,
            "brand_tier": self.brand_tier,
        }

    @staticmethod
    def from_dict(d):
        return Vehicle(d["vehicle_id"], d["customer_id"], d["reg_no"],
                        d["body_type"], d["brand_tier"])


class ServiceRequest:
    def __init__(self, service_id, vehicle_id, requirement, services, cost,
                 status="Pending", remarks="", date_created=""):
        self.service_id = service_id
        self.vehicle_id = vehicle_id
        self.requirement = requirement
        self.services = services  # list of service names
        self.cost = cost
        self.status = status
        self.remarks = remarks
        self.date_created = date_created

    def to_dict(self):
        return {
            "service_id": self.service_id,
            "vehicle_id": self.vehicle_id,
            "requirement": self.requirement,
            "services": self.services,
            "cost": self.cost,
            "status": self.status,
            "remarks": self.remarks,
            "date_created": self.date_created,
        }

    @staticmethod
    def from_dict(d):
        return ServiceRequest(
            d["service_id"], d["vehicle_id"], d["requirement"], d["services"],
            d["cost"], d.get("status", "Pending"), d.get("remarks", ""),
            d.get("date_created", ""),
        )
