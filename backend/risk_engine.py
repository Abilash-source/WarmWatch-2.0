
def calculate_environmental_risk(temperature, humidity=None, weather=""):
    """
    Calculates a prototype environmental attention level.
    This is not a medical risk assessment.
    """

    score = 0
    reasons = []

    # Temperature assessment
    if temperature <= 5:
        score += 4
        reasons.append("Very low outdoor temperature")
    elif temperature <= 10:
        score += 3
        reasons.append("Low outdoor temperature")
    elif temperature <= 15:
        score += 2
        reasons.append("Cold outdoor temperature")
    elif temperature <= 20:
        score += 1
        reasons.append("Cool outdoor temperature")

    # Weather condition assessment
    weather = weather.lower()

    if "snow" in weather or "freezing" in weather:
        score += 2
        reasons.append("Freezing weather condition")

    elif "fog" in weather:
        score += 1
        reasons.append("Foggy weather condition")

    # Humidity is contextual information, not a standalone
    # measure of cold exposure.
    if humidity is not None and not 0 <= humidity <= 100:
        raise ValueError("Humidity must be between 0 and 100")

    if score >= 5:
        level = "High"
    elif score >= 3:
        level = "Caution"
    else:
        level = "Normal"

    return {
        "score": score,
        "level": level,
        "reasons": reasons
    }


def calculate_attention_priority(environmental_risk, checkin_status):
    """
    Combines environmental attention and check-in status.
    """

    risk_level = environmental_risk["level"]

    status = checkin_status.lower()

    if status == "help":
        return {
            "priority": "Urgent",
            "reason": "Person explicitly requested assistance"
        }

    if status == "missed":
        if risk_level == "High":
            return {
                "priority": "Critical",
                "reason": "Missed check-in with high environmental concern"
            }

        return {
            "priority": "High",
            "reason": "Scheduled check-in was missed"
        }

    if status == "pending":
        if risk_level == "High":
            return {
                "priority": "High",
                "reason": "High environmental concern; check-in pending"
            }

        return {
            "priority": "Normal",
            "reason": "Check-in is still pending"
        }

    if status == "completed":
        return {
            "priority": "Caution" if risk_level != "Normal" else "Normal",
            "reason": "Check-in completed; review environmental conditions"
        }

    raise ValueError("Invalid check-in status")
