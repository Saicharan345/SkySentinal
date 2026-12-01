
from src.alert_engine import generate_alerts


def main():
    test_events = [
        {
            "event_id": "TEST_001",
            "timestamp_seconds": 5,
            "objects": [
                {"category": "person"}
            ],
            "telemetry": {
                "battery_percent": 15,
                "drone_status": "ACTIVE"
            }
        },
        {
            "event_id": "TEST_002",
            "timestamp_seconds": 10,
            "objects": [],
            "telemetry": {
                "battery_percent": 90,
                "drone_status": "LANDING"
            }
        }
    ]

    alerts = generate_alerts(test_events)

    print("Total test alerts:", len(alerts))

    for alert in alerts:
        print(
            alert["alert_type"],
            "|",
            alert["severity"],
            "|",
            alert["message"]
        )


if __name__ == "__main__":
    main()
