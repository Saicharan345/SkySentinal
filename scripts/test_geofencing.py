
from src.geofencing import check_geofence, monitor_geofence


# Test 1: Location at the center of the restricted zone
inside = check_geofence(
    16.5062,
    80.6480
)

# Test 2: Location outside the restricted zone
outside = check_geofence(
    16.5080,
    80.6480
)

print("TEST 1 — INSIDE ZONE")
print(inside)

print("\nTEST 2 — OUTSIDE ZONE")
print(outside)


# Test 3: Simulate entry and exit
test_telemetry = [
    {
        "timestamp_seconds": 0,
        "latitude": 16.5070,
        "longitude": 80.6480
    },
    {
        "timestamp_seconds": 1,
        "latitude": 16.5062,
        "longitude": 80.6480
    },
    {
        "timestamp_seconds": 2,
        "latitude": 16.5070,
        "longitude": 80.6480
    }
]

results = monitor_geofence(test_telemetry)

print("\nTEST 3 — GEOFENCE TRANSITIONS")

for result in results:
    print(
        result["timestamp_seconds"],
        result["status"],
        result["transition"],
        result["severity"]
    )

assert inside["inside_restricted_zone"] is True
assert outside["inside_restricted_zone"] is False
assert results[1]["transition"] == "ZONE_ENTRY"
assert results[2]["transition"] == "ZONE_EXIT"

print("\nAll geofencing tests passed!")
