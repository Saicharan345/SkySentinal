
import json
import os

from src.telemetry import generate_telemetry
from src.event_detector import detect_events


def main():
    input_path = "data/processed/frame_analysis.json"
    output_path = "data/processed/events.json"

    with open(input_path, "r", encoding="utf-8") as file:
        frame_analyses = json.load(file)

    telemetry_records = generate_telemetry(
        duration_seconds=15,
        interval_seconds=1
    )

    events = detect_events(
        frame_analyses,
        telemetry_records
    )

    os.makedirs("data/processed", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(events, file, indent=4)

    print("Event detection completed!")
    print("Total events detected:", len(events))
    print("Saved to:", output_path)

    print("\nDetected events:")
    print(json.dumps(events, indent=4))


if __name__ == "__main__":
    main()
