
import json
import re

from weather import get_current_weather
from risk_engine import (
    calculate_environmental_risk,
    calculate_attention_priority
)
import storage


def lambda_handler(event, context):
    try:
        body = event.get("body")

        if isinstance(body, str):
            body = json.loads(body)
        elif body is None:
            body = event

        person_name = body.get("person_name")

        if not person_name:
            raise ValueError("person_name is required")

        latitude = float(body["latitude"])
        longitude = float(body["longitude"])
        checkin_status = body["checkin_status"].lower()

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude")

        if checkin_status not in [
            "completed", "missed", "pending", "help"
        ]:
            raise ValueError("Invalid check-in status")

        # Use a supplied ID or generate a stable demo ID
        person_id = body.get("person_id")

        if not person_id:
            person_id = re.sub(
                r"[^a-z0-9]",
                "",
                person_name.lower()
            )

        # Register the person if not already stored
        existing_data = storage.get_all_data()

        person_exists = any(
            person["person_id"] == person_id
            for person in existing_data["people"]
        )

        if not person_exists:
            storage.add_person({
                "person_id": person_id,
                "name": person_name,
                "age": body.get("age"),
                "location": body.get("location"),
                "latitude": latitude,
                "longitude": longitude
            })

        # Retrieve live weather
        weather_data = get_current_weather(
            latitude,
            longitude
        )

        # Calculate environmental risk
        environmental_risk = calculate_environmental_risk(
            temperature=weather_data["temperature"],
            humidity=weather_data["humidity"],
            weather=weather_data["weather"]
        )

        # Calculate attention priority
        priority = calculate_attention_priority(
            environmental_risk,
            checkin_status
        )

        # Prepare result
        result = {
            "person_id": person_id,
            "person_name": person_name,
            "weather": weather_data,
            "environmental_risk": environmental_risk,
            "checkin_status": checkin_status,
            "attention": priority
        }

                # Save only when this is an actual check-in
        should_record = body.get("record_checkin", True)

        if should_record:
            storage.record_checkin(
                person_id,
                checkin_status,
                result,
                body.get("scheduled_slot")
            )

        # Successful response
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps(result)
        }

    except (
        KeyError,
        ValueError,
        TypeError,
        json.JSONDecodeError
    ) as error:
        return {
            "statusCode": 400,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps({"error": str(error)})
        }

    except RuntimeError as error:
        return {
            "statusCode": 503,
            "headers": {
                "Content-Type": "application/json"
            },
            "body": json.dumps({"error": str(error)})
        }
