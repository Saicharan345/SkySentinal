
import json
import os

from src.telemetry import generate_telemetry
from src.geofencing import monitor_geofence


# Generate simulated drone telemetry
telemetry = generate_telemetry(
    duration_seconds=15,
    interval_seconds=1
)

# Run geofencing
results = monitor_geofence(telemetry)

# Identify zone transitions
alerts = [
    result for result in results
    if result["transition"] is not None
]

# Save results
os.makedirs("data/processed", exist_ok=True)

output = {
    "total_observations": len(results),
    "total_transitions": len(alerts),
    "results": results
}

with open(
    "data/processed/geofence_results.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(output, file, indent=4)

print("Telemetry records:", len(telemetry))
print("Geofence observations:", len(results))
print("Geofence transitions:", len(alerts))

for alert in alerts:
    print(
        alert["transition"],
        alert["severity"],
        alert["timestamp_seconds"]
    )

print("\nGeofence pipeline test completed!")
