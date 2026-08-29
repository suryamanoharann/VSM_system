# VSM system

Command-line Vehicle Service Management System in Python 3, per the SRS.

## Requirements
- Python 3.9 or later. No third-party packages — standard library only.

## Run it
```bash
python3 main.py
```
(On Windows, use `py main.py` if `python3` isn't recognized.)

Unlike the ATM project, there's no auto-created demo data here — start by
adding a customer (option 1), then register a vehicle under their
Customer ID (option 3), then create a service request (option 5).

Quick walkthrough matching the SRS sample run (Section 6.3):
1. Option 1 → add a customer → note the Customer ID (e.g. `C001`)
2. Option 3 → register a vehicle under that Customer ID, reg. no. like
   `KL07AB1234`, body type Sedan, brand tier Standard → Vehicle ID `V001`
3. Option 5 → create a service request for `V001`, requirement text,
   select service `3` (Brake Service) → cost `Rs. 1440.00`, status `Pending`

## Run the tests
```bash
python3 -m unittest tests.test_service_system -v
```

## Files
| File | Layer |
|---|---|
| `main.py` | Presentation — menus, input/output |
| `service_system.py` | Business logic — service & pricing rules, status transitions |
| `models.py` | Data model — Customer, Vehicle, Service Request |
| `storage.py` | Storage — `customers.json`, `vehicles.json`, `services.json` |

The three JSON files are generated at runtime and are git-ignored.

## Status workflow (FR-7)
```
Pending -> In Progress -> Completed
              |   ^
              v   |
            On Hold
              |
              v
     Cannot Be Repaired (terminal)
```
On Hold and Cannot Be Repaired both require a remarks field explaining why.
