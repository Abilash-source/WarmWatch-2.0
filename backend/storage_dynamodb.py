
import os
import boto3

from decimal import Decimal
from datetime import datetime, timezone
from botocore.exceptions import ClientError


# -----------------------------------------
# DYNAMODB CONFIGURATION
# -----------------------------------------

TABLE_NAME = os.environ["DYNAMODB_TABLE"]

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

RECORD_ID = "WARMWATCH_MAIN"


# -----------------------------------------
# DYNAMODB DATA CONVERSION
# -----------------------------------------

def to_dynamodb(value):
    """Convert Python float values to DynamoDB-compatible Decimal."""

    if isinstance(value, float):
        return Decimal(str(value))

    if isinstance(value, dict):
        return {
            key: to_dynamodb(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            to_dynamodb(item)
            for item in value
        ]

    return value


def from_dynamodb(value):
    """Convert DynamoDB Decimal values to normal Python numbers."""

    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)

    if isinstance(value, dict):
        return {
            key: from_dynamodb(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            from_dynamodb(item)
            for item in value
        ]

    return value


# -----------------------------------------
# LOAD DATA FROM DYNAMODB
# -----------------------------------------

def load_data():

    try:
        response = table.get_item(
            Key={"WarmWatchData": RECORD_ID}
        )

        item = response.get("Item")

        if not item:
            return {
                "people": [],
                "checkins": [],
                "alerts": []
            }

        return from_dynamodb({
            "people": item.get("people", []),
            "checkins": item.get("checkins", []),
            "alerts": item.get("alerts", [])
        })

    except ClientError as error:
        raise RuntimeError(
            f"DynamoDB read failed: {error}"
        )


# -----------------------------------------
# SAVE DATA TO DYNAMODB
# -----------------------------------------

def save_data(data):

    try:
        table.put_item(
            Item={
                "WarmWatchData": RECORD_ID,
                "people": to_dynamodb(data["people"]),
                "checkins": to_dynamodb(data["checkins"]),
                "alerts": to_dynamodb(data["alerts"])
            }
        )

    except ClientError as error:
        raise RuntimeError(
            f"DynamoDB write failed: {error}"
        )


# -----------------------------------------
# ADD A NEW PERSON
# -----------------------------------------

def add_person(person):

    data = load_data()

    if any(
        p["person_id"] == person["person_id"]
        for p in data["people"]
    ):
        raise ValueError("Person already exists")

    data["people"].append(person)

    save_data(data)

    return person


# -----------------------------------------
# RECORD CHECK-IN
# -----------------------------------------


def record_checkin(
    person_id,
    status,
    analysis=None,
    scheduled_slot=None,
    checkin_method="Volunteer-assisted",
    confirmed_by=""
):

    valid_statuses = [
        "completed",
        "missed",
        "pending",
        "help"
    ]

    if status not in valid_statuses:
        raise ValueError("Invalid check-in status")

    if checkin_method not in [
        "Self",
        "Volunteer-assisted"
    ]:
        raise ValueError("Invalid check-in method")

    data = load_data()

    if not any(
        person["person_id"] == person_id
        for person in data["people"]
    ):
        raise ValueError("Person not found")

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    record = {
        "person_id": person_id,
        "status": status,
        "timestamp": timestamp,
        "analysis": analysis,
        "scheduled_slot": scheduled_slot,
        "checkin_method": checkin_method,
        "confirmed_by": confirmed_by
    }

    data["checkins"].append(record)

    # ALERT MANAGEMENT
    if analysis:

        attention = analysis.get("attention", {})

        priority = attention.get("priority")
        reason = attention.get("reason")

        if priority in ["High", "Critical", "Urgent"]:

            existing = next(
                (
                    alert
                    for alert in data["alerts"]
                    if alert.get("person_id") == person_id
                    and alert.get("status", "Active") in [
                        "Active",
                        "Acknowledged"
                    ]
                ),
                None
            )

            if existing:

                ranks = {
                    "High": 1,
                    "Urgent": 2,
                    "Critical": 3
                }

                if ranks[priority] > ranks.get(
                    existing.get("priority"), 0
                ):
                    existing["priority"] = priority
                    existing["reason"] = reason
                    existing["updated_at"] = timestamp

            else:

                data["alerts"].append({
                    "alert_id": (
                        f"ALERT-{len(data['alerts']) + 1:04d}"
                    ),
                    "person_id": person_id,
                    "priority": priority,
                    "reason": reason,
                    "timestamp": timestamp,
                    "status": "Active",
                    "acknowledged_at": None,
                    "resolved_at": None
                })

    save_data(data)

    return record


    valid_statuses = [
        "completed",
        "missed",
        "pending",
        "help"
    ]

    if status not in valid_statuses:
        raise ValueError("Invalid check-in status")

    data = load_data()

    if not any(
        person["person_id"] == person_id
        for person in data["people"]
    ):
        raise ValueError("Person not found")

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    record = {
        "person_id": person_id,
        "status": status,
        "timestamp": timestamp,
        "analysis": analysis,
        "scheduled_slot": scheduled_slot
    }

    # Keep every check-in in history
    data["checkins"].append(record)

    # -------------------------------------
    # ALERT MANAGEMENT
    # -------------------------------------

    if analysis:

        attention = analysis.get("attention", {})

        priority = attention.get("priority")
        reason = attention.get("reason")

        if priority in ["High", "Critical", "Urgent"]:

            # Find an existing unresolved alert
            existing = next(
                (
                    alert
                    for alert in data["alerts"]
                    if alert.get("person_id") == person_id
                    and alert.get("status", "Active") in [
                        "Active",
                        "Acknowledged"
                    ]
                ),
                None
            )

            if existing:

                # Upgrade priority only when necessary
                ranks = {
                    "High": 1,
                    "Urgent": 2,
                    "Critical": 3
                }

                if ranks[priority] > ranks.get(
                    existing.get("priority"), 0
                ):

                    existing["priority"] = priority
                    existing["reason"] = reason
                    existing["updated_at"] = timestamp

            else:

                # Create a new alert
                data["alerts"].append({
                    "alert_id": (
                        f"ALERT-{len(data['alerts']) + 1:04d}"
                    ),
                    "person_id": person_id,
                    "priority": priority,
                    "reason": reason,
                    "timestamp": timestamp,
                    "status": "Active",
                    "acknowledged_at": None,
                    "resolved_at": None
                })

    save_data(data)

    return record


# -----------------------------------------
# GET ALL DATA
# -----------------------------------------

def get_all_data():

    return load_data()


# -----------------------------------------
# UPDATE ALERT STATUS
# -----------------------------------------

def update_alert_status(alert_id, new_status):

    if new_status not in [
        "Acknowledged",
        "Resolved"
    ]:
        raise ValueError("Invalid alert status")

    data = load_data()

    alert = next(
        (
            item
            for item in data["alerts"]
            if item.get("alert_id") == alert_id
        ),
        None
    )

    if not alert:
        raise ValueError("Alert not found")

    if alert.get("status") == "Resolved":
        raise ValueError("Resolved alert cannot be changed")

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    alert["status"] = new_status

    if new_status == "Acknowledged":
        alert["acknowledged_at"] = timestamp

    elif new_status == "Resolved":
        alert["resolved_at"] = timestamp

    save_data(data)

    return alert


# -----------------------------------------
# SET PERSON CHECK-IN SCHEDULE
# -----------------------------------------

def set_person_schedule(person_id, scheduled_times):

    data = load_data()

    person = next(
        (
            item
            for item in data["people"]
            if item["person_id"] == person_id
        ),
        None
    )

    if not person:
        raise ValueError("Person not found")

    if (
        not isinstance(scheduled_times, list)
        or not scheduled_times
    ):
        raise ValueError(
            "Provide at least one scheduled time"
        )

    for scheduled_time in scheduled_times:

        try:
            datetime.strptime(
                scheduled_time,
                "%H:%M"
            )

        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid time format: {scheduled_time}. Use HH:MM"
            )

    person["scheduled_times"] = sorted(
        set(scheduled_times)
    )

    save_data(data)

    return person


# -----------------------------------------
# GET PERSON CHECK-IN SCHEDULE
# -----------------------------------------

def get_person_schedule(person_id):

    data = load_data()

    person = next(
        (
            item
            for item in data["people"]
            if item["person_id"] == person_id
        ),
        None
    )

    if not person:
        raise ValueError("Person not found")

    return person.get("scheduled_times", [])
