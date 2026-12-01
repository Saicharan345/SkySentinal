
import json

from src.frame_indexer import index_data, get_all_events


def main():
    with open(
        "data/processed/frame_analysis.json",
        "r",
        encoding="utf-8"
    ) as file:
        frame_analyses = json.load(file)

    with open(
        "data/processed/events.json",
        "r",
        encoding="utf-8"
    ) as file:
        events = json.load(file)

    index_data(frame_analyses, events)

    stored_events = get_all_events()

    print("\nTotal events stored:", len(stored_events))

    print("\nEvents retrieved from database:")
    for event in stored_events:
        print(
            event["event_id"],
            "|",
            event["event_type"],
            "|",
            event["summary"]
        )


if __name__ == "__main__":
    main()
