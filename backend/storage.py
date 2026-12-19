
import json
from pathlib import Path
from datetime import datetime, timezone


DATA_FILE = Path(__file__).parent / "warmwatch_data.json"


def load_data():
    if not DATA_FILE.exists():
        return {
            "people": [],
            "checkins": [],
            "alerts": []
        }

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# Add a new person
def add_person(person):
    data = load_data()

    existing = next(
        (
            p for p in data["people"]
            if p["person_id"] == person["person_id"]
        ),
        None
    )

    if existing:
        raise ValueError("Person already exists")

    data["people"].append(person)

    save_data(data)

    return person


# Record check-in and manage alerts
def record_checkin(person_id, status, analysis=None, scheduled_slot=None):

    valid_statuses = [
        "completed",
        "missed",
        "pending",
        "help"
    ]

    if status not in valid_statuses:
        raise ValueError("Invalid check-in status")

    data = load_data()

    person_exists = any(
        p["person_id"] == person_id
        for p in data["people"]
    )

    if not person_exists:
        raise ValueError("Person not found")

    # Record every check-in
    record = {
        "person_id": person_id,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "analysis": analysis,
        "scheduled_slot": scheduled_slot
    }

    data["checkins"].append(record)

    # Duplicate alert prevention
    if analysis:

        priority = analysis.get(
            "attention", {}
        ).get("priority")

        reason = analysis.get(
            "attention", {}
        ).get("reason")

        if priority in ["High", "Critical", "Urgent"]:

            # Find existing unresolved alert
            existing_alert = next(
                (
                    alert for alert in data["alerts"]
                    if alert.get("person_id") == person_id
                    and alert.get("status", "Active")
                    in ["Active", "Acknowledged"]
                ),
                None
            )

            if existing_alert:

                # Priority ranking
                priority_rank = {
                    "High": 1,
                    "Urgent": 2,
                    "Critical": 3
                }

                # Upgrade only when new priority is higher
                if priority_rank[priority] > priority_rank.get(
                    existing_alert.get("priority"), 0
                ):

                    existing_alert["priority"] = priority
                    existing_alert["reason"] = reason
                    existing_alert["updated_at"] = record["timestamp"]

            else:

                # Create new alert
                data["alerts"].append({
                    "alert_id": f"ALERT-{len(data['alerts']) + 1:04d}",
                    "person_id": person_id,
                    "priority": priority,
                    "reason": reason,
                    "timestamp": record["timestamp"],
                    "status": "Active",
                    "acknowledged_at": None,
                    "resolved_at": None
                })

    # Save check-in and alert data
    save_data(data)

    return record


# Retrieve all stored data
def get_all_data():
    return load_data()


# Update alert lifecycle status
def update_alert_status(alert_id, new_status):

    valid_statuses = [
        "Acknowledged",
        "Resolved"
    ]

    if new_status not in valid_statuses:
        raise ValueError("Invalid alert status")

    data = load_data()

    alert = next(
        (
            item for item in data["alerts"]
            if item.get("alert_id") == alert_id
        ),
        None
    )

    if not alert:
        raise ValueError("Alert not found")

    if alert.get("status") == "Resolved":
        raise ValueError("Resolved alert cannot be changed")

    alert["status"] = new_status

    if new_status == "Acknowledged":
        alert["acknowledged_at"] = (
            datetime.now(timezone.utc).isoformat()
        )

    if new_status == "Resolved":
        alert["resolved_at"] = (
            datetime.now(timezone.utc).isoformat()
        )

    save_data(data)

    return alert


# Set person's check-in schedule
def set_person_schedule(person_id, scheduled_times):

    data = load_data()

    person = next(
        (
            p for p in data["people"]
            if p["person_id"] == person_id
        ),
        None
    )

    if not person:
        raise ValueError("Person not found")

    if not isinstance(scheduled_times, list) or not scheduled_times:
        raise ValueError("Provide at least one scheduled time")

    # Validate time format
    for time in scheduled_times:

        try:
            datetime.strptime(time, "%H:%M")

        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid time format: {time}. Use HH:MM"
            )

    person["scheduled_times"] = sorted(set(scheduled_times))

    save_data(data)

    return person


# Get person's check-in schedule
def get_person_schedule(person_id):

    data = load_data()

    person = next(
        (
            p for p in data["people"]
            if p["person_id"] == person_id
        ),
        None
    )

    if not person:
        raise ValueError("Person not found")

    return person.get("scheduled_times", [])
