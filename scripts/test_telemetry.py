
import json
from src.telemetry import generate_telemetry


def main():
    records = generate_telemetry(
        duration_seconds=15,
        interval_seconds=1
    )

    print("Total telemetry records:", len(records))
    print("\nFirst telemetry record:")
    print(json.dumps(records[0], indent=4))

    print("\nLast telemetry record:")
    print(json.dumps(records[-1], indent=4))


if __name__ == "__main__":
    main()
