
from src.object_tracker import ObjectTracker


def test_object_tracking():

    tracker = ObjectTracker(iou_threshold=0.3)

    frame_1 = {
        "objects": [
            {
                "category": "person",
                "description": "Person standing",
                "color": "yellow",
                "bounding_box_2d": [100, 100, 300, 300]
            }
        ]
    }

    frame_2 = {
        "objects": [
            {
                "category": "person",
                "description": "Person standing",
                "color": "yellow",
                "bounding_box_2d": [110, 110, 310, 310]
            }
        ]
    }

    result_1 = tracker.update(
        frame_1, 0, 640, 480
    )

    result_2 = tracker.update(
        frame_2, 1, 640, 480
    )

    assert result_1[0]["track_id"] == "PERSON_001"
    assert result_2[0]["track_id"] == "PERSON_001"

    summary = tracker.get_track_summary()

    assert summary[0]["observations"] == 2

    print("Object tracking test passed!")
    print("Track ID:", summary[0]["track_id"])
    print("Observations:", summary[0]["observations"])


if __name__ == "__main__":
    test_object_tracking()
