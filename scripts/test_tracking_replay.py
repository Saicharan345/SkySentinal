
import json
import cv2

from src.object_tracker import ObjectTracker


with open(
    "data/processed/frame_analysis.json",
    "r",
    encoding="utf-8"
) as file:
    frames = json.load(file)


tracker = ObjectTracker(
    iou_threshold=0.3,
    max_center_distance=180,
    max_missing_frames=2
)


for frame in frames:

    image = cv2.imread(frame["image_path"])

    if image is None:
        raise ValueError(
            f"Cannot read image: {frame['image_path']}"
        )

    height, width = image.shape[:2]

    tracked_objects = tracker.update(
        analysis=frame["analysis"],
        timestamp=frame["timestamp_seconds"],
        image_width=width,
        image_height=height
    )

    print(
        frame["frame_id"],
        [
            (obj["track_id"], obj["bounding_box"])
            for obj in tracked_objects
        ]
    )


print("\nFINAL TRACK SUMMARY")

for track in tracker.get_track_summary():
    print(track)

print("\nTracking replay completed!")
