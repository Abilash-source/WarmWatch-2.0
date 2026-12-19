
import json
import urllib.request
import urllib.error


def describe_weather_code(code):
    """Convert Open-Meteo weather codes into readable descriptions."""

    weather_codes = {
        0: "Clear",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Cloudy",
        45: "Fog",
        48: "Freezing fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Light rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Light snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Heavy rain showers",
        95: "Thunderstorm"
    }

    return weather_codes.get(code, "Unknown")


def get_current_weather(latitude, longitude):
    """Fetch current outdoor weather for a given location."""

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        "&current=temperature_2m,relative_humidity_2m,weather_code"
        "&timezone=auto"
    )

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "WarmWatch/1.0"}
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        current = data["current"]

        return {
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "weather": describe_weather_code(
                current["weather_code"]
            ),
            "time": current["time"]
        }

    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(f"Weather service unavailable: {error}")

    except (KeyError, ValueError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Invalid weather response: {error}")
