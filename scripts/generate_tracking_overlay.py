
import os
import json
import cv2

from src.object_tracker import ObjectTracker


# Project output folders
OUTPUT_DIR = "data/processed/tracking_overlay"
TRACKING_FILE = "data/processed/tracking_results.json"
FRAME_FILE = "data/processed/frame_analysis.json"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# Load analyzed frames
with open(FRAME_FILE, "r", encoding="utf-8") as file:
    frames = json.load(file)


# Use improved object tracker
tracker = ObjectTracker(
    iou_threshold=0.3,
    max_center_distance=180,
    max_missing_frames=2
)

tracking_results = {
    "frames": [],
    "total_unique_tracks": 0,
    "total_tracking_observations": 0
}


for frame in frames:

    frame_id = frame["frame_id"]
    timestamp = frame["timestamp_seconds"]
    image_path = frame["image_path"]

    image = cv2.imread(image_path)

    if image is None:
        print(f"Could not load: {image_path}")
        continue

    height, width = image.shape[:2]

    # Update object tracking
    tracked_objects = tracker.update(
        analysis=frame["analysis"],
        timestamp=timestamp,
        image_width=width,
        image_height=height
    )

    # Draw timestamp header
    cv2.rectangle(image, (0, 0), (width, 42), (20, 25, 35), -1)

    cv2.putText(
        image,
        f"SKYSENTINEL | {timestamp:.1f}s",
        (12, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )

    # Draw detected objects
    for obj in tracked_objects:

        x1, y1, x2, y2 = obj["bounding_box"]

        category = obj["category"].upper()
        track_id = obj["track_id"]

        # Different colors for different categories
        if category == "PERSON":
            color = (0, 220, 255)
        elif category == "VEHICLE":
            color = (255, 180, 0)
        else:
            color = (0, 255, 0)

        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        label = f"{category} | {track_id}"

        cv2.rectangle(
            image,
            (x1, max(42, y1 - 25)),
            (min(width, x1 + 220), y1),
            color,
            -1
        )

        cv2.putText(
            image,
            label,
            (x1 + 4, max(60, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 0, 0),
            1
        )

    # Save annotated frame
    output_path = os.path.join(
        OUTPUT_DIR,
        f"{frame_id}_tracked.jpg"
    )

    cv2.imwrite(output_path, image)

    tracking_results["frames"].append({
        "frame_id": frame_id,
        "timestamp_seconds": timestamp,
        "tracked_objects": tracked_objects,
        "annotated_image": output_path
    })

    print(
        f"{frame_id}: {len(tracked_objects)} objects | "
        f"Saved: {output_path}"
    )


# Generate final tracking summary
summary = tracker.get_track_summary()

tracking_results["active_track_summaries"] = summary
tracking_results["total_unique_tracks"] = len(summary)
tracking_results["total_tracking_observations"] = sum(
    item["observations"] for item in summary
)

# Save updated tracking results
with open(TRACKING_FILE, "w", encoding="utf-8") as file:
    json.dump(tracking_results, file, indent=4)

print("\n========== TRACKING VISUALIZATION ==========")
print("Unique tracks:", tracking_results["total_unique_tracks"])
print(
    "Tracking observations:",
    tracking_results["total_tracking_observations"]
)
print("Output folder:", OUTPUT_DIR)
print("Tracking results updated successfully!")
