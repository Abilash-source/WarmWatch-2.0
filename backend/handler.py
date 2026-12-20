
import json
import re
import uuid

from datetime import datetime, timezone

from weather import get_current_weather

from risk_engine import (
    calculate_environmental_risk,
    calculate_attention_priority
)

import storage_dynamodb as storage


# -----------------------------------------
# API RESPONSE
# -----------------------------------------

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


# -----------------------------------------
# LAMBDA HANDLER
# -----------------------------------------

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

        # ---------------------------------
        # GET ENDPOINTS
        # ---------------------------------

        if method == "GET":

            if path == "/health":
                return response(
                    200,
                    {"status": "healthy"}
                )

            if path == "/data":
                return response(
                    200,
                    storage.get_all_data()
                )

            return response(
                404,
                {"error": "Endpoint not found"}
            )

        # ---------------------------------
        # PARSE REQUEST BODY
        # ---------------------------------

        raw_body = event.get("body")

        if isinstance(raw_body, str):
            body = json.loads(raw_body) if raw_body else {}

        elif isinstance(raw_body, dict):
            body = raw_body

        else:
            body = event

        # ---------------------------------
        # REGISTER A NEW ELDERLY PERSON
        # ---------------------------------

        if method == "POST" and path == "/register":

            person_name = (
                body.get("name") or ""
            ).strip()

            location = (
                body.get("location") or ""
            ).strip()

            registrant_name = (
                body.get("registrant_name") or ""
            ).strip()

            registrant_role = body.get("registrant_role", "")

            registrant_phone = (
                body.get("registrant_phone") or ""
            ).strip()

            if not person_name or not location:
                raise ValueError(
                    "Person name and location are required"
                )

            if not registrant_name or not registrant_phone:
                raise ValueError(
                    "Registrant name and contact number are required"
                )

            age = int(body.get("age", 0))
            latitude = float(body.get("latitude"))
            longitude = float(body.get("longitude"))

            if not 60 <= age <= 120:
                raise ValueError(
                    "Age must be between 60 and 120"
                )

            if not -90 <= latitude <= 90:
                raise ValueError("Invalid latitude")

            if not -180 <= longitude <= 180:
                raise ValueError("Invalid longitude")

            if registrant_role not in [
                "Family",
                "Friend",
                "Neighbour",
                "Volunteer"
            ]:
                raise ValueError(
                    "Invalid registrant relationship"
                )

            if body.get("consent_confirmed") is not True:
                raise ValueError(
                    "Consent from the elderly person is required"
                )

            # Generate unique person ID
            person_id = (
                "P-" + uuid.uuid4().hex[:8].upper()
            )

            # Create person record
            person = {
                "person_id": person_id,
                "name": person_name,
                "age": age,
                "location": location,
                "address": (
                    body.get("address") or ""
                ).strip(),
                "latitude": latitude,
                "longitude": longitude,
                "phone": (
                    body.get("phone") or ""
                ).strip(),
                "registered_by": registrant_name,
                "registrant_role": registrant_role,
                "registrant_phone": registrant_phone,
                "consent_confirmed": True,
                "registered_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            # Save person in DynamoDB
            storage.add_person(person)

            return response(
                201,
                {
                    "message": "Person registered successfully",
                    "person": person
                }
            )

        # ---------------------------------
        # UPDATE ALERT STATUS
        # ---------------------------------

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

            return response(
                200,
                {
                    "message": "Alert status updated",
                    "result": updated
                }
            )

        # ---------------------------------
        # CHECK-IN AND ANALYSIS ENDPOINTS
        # ---------------------------------

        if method == "POST" and path == "/analyze":

            body["record_checkin"] = False

        elif method == "POST" and path == "/checkin":

            body["record_checkin"] = True

        elif method and method != "POST":

            return response(
                404,
                {"error": "Endpoint not found"}
            )

        elif method == "POST" and path not in [
            "/analyze",
            "/checkin",
            "/alert-status"
        ]:

            return response(
                404,
                {"error": "Endpoint not found"}
            )

        # ---------------------------------
        # VALIDATE PERSON DETAILS
        # ---------------------------------

        person_name = body.get("person_name")

        if not person_name:
            raise ValueError(
                "person_name is required"
            )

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
            raise ValueError(
                "Invalid check-in status"
            )

        person_id = body.get("person_id")

        if not person_id:

            person_id = re.sub(
                r"[^a-z0-9]",
                "",
                person_name.lower()
            )

        # ---------------------------------
        # REGISTER PERSON IF NOT PRESENT
        # ---------------------------------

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
                "address": (
                    body.get("address") or ""
                ).strip(),
                "latitude": latitude,
                "longitude": longitude
            })

        # ---------------------------------
        # GET CURRENT WEATHER
        # ---------------------------------

        weather_data = get_current_weather(
            latitude,
            longitude
        )

        # ---------------------------------
        # CALCULATE ENVIRONMENTAL RISK
        # ---------------------------------

        environmental_risk = calculate_environmental_risk(
            temperature=weather_data["temperature"],
            humidity=weather_data["humidity"],
            weather=weather_data["weather"]
        )

        # ---------------------------------
        # CALCULATE ATTENTION PRIORITY
        # ---------------------------------

        priority = calculate_attention_priority(
            environmental_risk,
            checkin_status
        )

        # ---------------------------------
        # BUILD ANALYSIS RESULT
        # ---------------------------------

        result = {
            "person_id": person_id,
            "person_name": person_name,
            "weather": weather_data,
            "environmental_risk": environmental_risk,
            "checkin_status": checkin_status,
            "attention": priority
        }

        # ---------------------------------
        # SAVE ACTUAL CHECK-INS ONLY
        # ---------------------------------

        should_record = body.get(
            "record_checkin",
            True
        )

        if should_record:

           storage.record_checkin(
           person_id,
          checkin_status,
          result,
          body.get("scheduled_slot"),
           body.get("checkin_method", "Volunteer-assisted"),
           body.get("confirmed_by", "")
)

        return response(200, result)

    # -------------------------------------
    # ERROR HANDLING
    # -------------------------------------

    except (
        KeyError,
        ValueError,
        TypeError,
        json.JSONDecodeError
    ) as error:

        return response(
            400,
            {"error": str(error)}
        )

    except RuntimeError as error:

        return response(
            503,
            {"error": str(error)}
        )

    except Exception as error:

        return response(
            500,
            {"error": str(error)}
        )
