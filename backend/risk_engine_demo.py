
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from risk_engine import (
    calculate_environmental_risk,
    calculate_attention_priority
)


# Test person 1
ravi = calculate_environmental_risk(
    temperature=18,
    humidity=65,
    weather="Cloudy"
)

ravi_priority = calculate_attention_priority(
    ravi,
    "completed"
)


# Test person 2
lakshmi = calculate_environmental_risk(
    temperature=8,
    humidity=85,
    weather="Fog"
)

lakshmi_priority = calculate_attention_priority(
    lakshmi,
    "missed"
)


print("RAVI")
print(ravi)
print(ravi_priority)

print("\nLAKSHMI")
print(lakshmi)
print(lakshmi_priority)


assert ravi_priority["priority"] == "Normal"
assert lakshmi_priority["priority"] == "High"

print("\nAll tests passed!")
