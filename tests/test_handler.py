
import sys
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "backend")
)

import storage
from handler import lambda_handler
original_data_file = storage.DATA_FILE

# Use separate temporary storage for this test
temp_dir = tempfile.TemporaryDirectory()
storage.DATA_FILE = Path(temp_dir.name) / "test_data.json"

storage.save_data({
    "people": [],
    "checkins": [],
    "alerts": []
})

sample_event = {
    "body": json.dumps({
        "person_id": "P002",
        "person_name": "Lakshmi",
        "age": 72,
        "location": "Ooty",
        "latitude": 11.4064,
        "longitude": 76.6932,
        "checkin_status": "missed"
    })
}

mock_weather = {
    "temperature": 8,
    "humidity": 85,
    "weather": "Fog",
    "time": "2026-12-19T12:30"
}

with patch(
    "handler.get_current_weather",
    return_value=mock_weather
):
    response = lambda_handler(sample_event, None)

result = json.loads(response["body"])

print("HTTP status:", response["statusCode"])
print("Priority:", result["attention"]["priority"])

# Verify database records
saved_data = storage.get_all_data()

print("People stored:", len(saved_data["people"]))
print("Check-ins stored:", len(saved_data["checkins"]))
print("Alerts stored:", len(saved_data["alerts"]))

assert response["statusCode"] == 200
assert result["attention"]["priority"] == "High"
assert len(saved_data["people"]) == 1
assert len(saved_data["checkins"]) == 1
assert len(saved_data["alerts"]) == 1

print("\nBackend and storage integration passed!")

temp_dir.cleanup()
storage.DATA_FILE = original_data_file
