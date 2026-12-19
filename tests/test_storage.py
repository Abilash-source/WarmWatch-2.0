
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "backend")
)

import storage

# Start with clean test data
storage.save_data({
    "people": [],
    "checkins": [],
    "alerts": []
})

# Add Ravi
storage.add_person({
    "person_id": "P001",
    "name": "Ravi Kumar",
    "age": 75,
    "location": "Coimbatore"
})

# Add Lakshmi
storage.add_person({
    "person_id": "P002",
    "name": "Lakshmi",
    "age": 72,
    "location": "Ooty"
})

# Record Ravi's completed check-in
storage.record_checkin("P001", "completed")

# Record Lakshmi's missed check-in with high attention
storage.record_checkin(
    "P002",
    "missed",
    {
        "attention": {
            "priority": "High",
            "reason": "Scheduled check-in was missed"
        }
    }
)

# Verify stored information
data = storage.get_all_data()

assert len(data["people"]) == 2
assert len(data["checkins"]) == 2
assert len(data["alerts"]) == 1
assert data["alerts"][0]["priority"] == "High"

print("People:", len(data["people"]))
print("Check-ins:", len(data["checkins"]))
print("Alerts:", len(data["alerts"]))
print("\nStorage test passed!")
