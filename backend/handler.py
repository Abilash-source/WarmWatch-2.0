
import json
import re

from weather import get_current_weather
from risk_engine import (
    calculate_environmental_risk,
    calculate_attention_priority
)
import storage_dynamodb as storage


def response(status_code, data):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
        },
        "body": json.dumps(data, default=str)
    }


def lambda_handler(event, context):
    try:
        # Identify API Gateway request
        request_context = event.get("requestContext", {})
        http_context = request_context.get("http", {})

        method = (
            http_context.get("method")
            or event.get("httpMethod")
        )

        path = (
            event.get("rawPath")
            or event.get("path")
            or ""
        )

        # Remove API Gateway stage prefix
        stage = request_context.get("stage")

        if stage and stage != "$default":
            stage_prefix = f"/{stage}"

            if path == stage_prefix:
                path = "/"
            elif path.startswith(stage_prefix + "/"):
                path = path[len(stage_prefix):]

        # Handle browser preflight requests
        if method == "OPTIONS":
            return response(204, {})

        # GET endpoints
        if method == "GET":

            if path == "/health":
                return response(200, {"status": "healthy"})

            if path == "/data":
                return response(200, storage.get_all_data())

            return response(404, {"error": "Endpoint not found"})

        # Parse request body
        raw_body = event.get("body")

        if isinstance(raw_body, str):
            body = json.loads(raw_body) if raw_body else {}

        elif isinstance(raw_body, dict):
            body = raw_body

        else:
            body = event

        # POST: update alert status
        if method == "POST" and path == "/alert-status":

            alert_id = body.get("alert_id")
            status = body.get("status")

            if not alert_id or not status:
                raise ValueError(
                    "alert_id and status are required"
                )

            updated = storage.update_alert_status(
                alert_id,
                status
            )

            return response(200, {
                "message": "Alert status updated",
                "result": updated
            })

        # POST: determine whether to save a check-in
        if method == "POST" and path == "/analyze":
            body["record_checkin"] = False

        elif method == "POST" and path == "/checkin":
            body["record_checkin"] = True

        elif method and method != "POST":
            return response(404, {"error": "Endpoint not found"})

        elif method == "POST" and path not in [
            "/analyze",
            "/checkin",
            "/alert-status"
        ]:
            return response(404, {"error": "Endpoint not found"})

        # Validate person details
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
            "completed",
            "missed",
            "pending",
            "help"
        ]:
            raise ValueError("Invalid check-in status")

        person_id = body.get("person_id")

        if not person_id:
            person_id = re.sub(
                r"[^a-z0-9]",
                "",
                person_name.lower()
            )

        # Register person if not already stored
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

        # Get current weather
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

        result = {
            "person_id": person_id,
            "person_name": person_name,
            "weather": weather_data,
            "environmental_risk": environmental_risk,
            "checkin_status": checkin_status,
            "attention": priority
        }

        # Save only actual check-ins
        should_record = body.get("record_checkin", True)

        if should_record:
            storage.record_checkin(
                person_id,
                checkin_status,
                result,
                body.get("scheduled_slot")
            )

        return response(200, result)

    except (
        KeyError,
        ValueError,
        TypeError,
        json.JSONDecodeError
    ) as error:
        return response(400, {"error": str(error)})

    except RuntimeError as error:
        return response(503, {"error": str(error)})

    except Exception as error:
        return response(500, {"error": str(error)})
