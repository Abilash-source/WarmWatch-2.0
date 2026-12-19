
import sys
import json
import urllib.request
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "backend")
)

from weather import get_current_weather
from risk_engine import calculate_environmental_risk


mock_api_response = {
    "current": {
        "temperature_2m": 8,
        "relative_humidity_2m": 85,
        "weather_code": 45,
        "time": "2026-12-19T12:30"
    }
}

mock_response = MagicMock()

mock_response.read.return_value = json.dumps(
    mock_api_response
).encode("utf-8")

mock_response.__enter__.return_value = mock_response
mock_response.__exit__.return_value = False

locations = {
    "Coimbatore": (11.0168, 76.9558),
    "Ooty": (11.4064, 76.6932)
}

for city, coordinates in locations.items():

    latitude, longitude = coordinates

    with patch(
        "urllib.request.urlopen",
        return_value=mock_response
    ) as mock_urlopen:

        weather_data = get_current_weather(
            latitude,
            longitude
        )

        assert mock_urlopen.called

    assert weather_data["temperature"] == 8
    assert weather_data["humidity"] == 85
    assert weather_data["weather"] == "Fog"

    risk = calculate_environmental_risk(
        temperature=weather_data["temperature"],
        humidity=weather_data["humidity"],
        weather=weather_data["weather"]
    )

    assert risk["level"] == "Caution"

    print(f"\n--- {city} ---")
    print("Weather:", weather_data)
    print("Environmental attention:", risk)

print("\nWeather integration tests passed!")
