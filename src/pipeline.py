
import json
import os
import sqlite3
import time
import cv2

from src.video_processor import extract_frames
from src.vision_analyzer import VisionAnalyzer
from src.telemetry import generate_telemetry
from src.event_detector import detect_events
from src.frame_indexer import index_data
from src.object_tracker import ObjectTracker
from src.geofencing import monitor_geofence


DATABASE_PATH = "data/sky_sentinel.db"
PROCESSED_DIR = "data/processed"


def select_frames(frames, max_frames):
    """Select frames evenly across the complete video."""

    if len(frames) <= max_frames:
        return frames

    if max_frames <= 1:
        return [frames[0]]

    indexes = [
        round(i * (len(frames) - 1) / (max_frames - 1))
        for i in range(max_frames)
    ]

    return [frames[index] for index in indexes]


def process_video(video_path, sample_interval=1.0, max_frames=5):
    """
    Complete pipeline:

    Video -> Frames -> Gemini -> Object Tracking ->
    Telemetry -> Geofencing -> Events -> SQLite.
    """

    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    if max_frames < 1:
        raise ValueError("max_frames must be at least 1")

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    print("STEP 1: Extracting video frames...")

    frames = extract_frames(
        video_path=video_path,
        output_dir="data/frames",
        sample_interval=sample_interval
    )

    if not frames:
        raise ValueError("No frames could be extracted.")

    selected_frames = select_frames(frames, max_frames)

    print(f"Total extracted frames: {len(frames)}")
    print(f"Frames selected for AI analysis: {len(selected_frames)}")

    print("\nSTEP 2: Starting Gemini vision analysis...")

    analyzer = VisionAnalyzer()
    frame_analyses = []

    for index, frame in enumerate(selected_frames):

        print(
            f"Analyzing {frame['frame_id']} "
            f"({index + 1}/{len(selected_frames)})"
        )

        analysis = analyzer.analyze_frame(frame["image_path"])

        frame_analyses.append({
            "frame_id": frame["frame_id"],
            "timestamp_seconds": frame["timestamp_seconds"],
            "image_path": frame["image_path"],
            "analysis": analysis
        })

        print("Analysis successful!")

        if index < len(selected_frames) - 1:
            time.sleep(2)

    print("\nSTEP 3: Tracking detected objects...")

    tracker = ObjectTracker(
        iou_threshold=0.3,
        max_center_distance=180,
        max_missing_frames=2
    )

    tracking_results = []

    for frame_data in frame_analyses:

        image = cv2.imread(frame_data["image_path"])

        if image is None:
            raise ValueError(
                f"Could not read frame: {frame_data['image_path']}"
            )

        image_height, image_width = image.shape[:2]

        tracked_objects = tracker.update(
            analysis=frame_data["analysis"],
            timestamp=frame_data["timestamp_seconds"],
            image_width=image_width,
            image_height=image_height
        )

        frame_data["tracked_objects"] = tracked_objects

        tracking_results.append({
            "frame_id": frame_data["frame_id"],
            "timestamp_seconds": frame_data["timestamp_seconds"],
            "tracked_objects": tracked_objects
        })

        print(
            f"{frame_data['frame_id']}: "
            f"{len(tracked_objects)} objects tracked"
        )

    track_summaries = tracker.get_track_summary()

    unique_track_ids = {
        obj["track_id"]
        for result in tracking_results
        for obj in result["tracked_objects"]
    }

    print(f"Unique object tracks: {len(unique_track_ids)}")

    print("\nSTEP 4: Generating simulated telemetry...")

    duration = max(
        1,
        int(frames[-1]["timestamp_seconds"]) + 1
    )

    telemetry_records = generate_telemetry(
        duration_seconds=duration,
        interval_seconds=1
    )

    print(f"Telemetry records generated: {len(telemetry_records)}")

    print("\nSTEP 5: Monitoring restricted geographic zones...")

    geofence_results = monitor_geofence(telemetry_records)

    geofence_alerts = [
        result for result in geofence_results
        if result["transition"] is not None
    ]

    print(f"Geofence observations: {len(geofence_results)}")
    print(f"Geofence transitions: {len(geofence_alerts)}")

    for alert in geofence_alerts:
        print(
            f"{alert['transition']} | "
            f"{alert['severity']} | "
            f"{alert['timestamp_seconds']} seconds"
        )

    print("\nSTEP 6: Detecting security events...")

    events = detect_events(frame_analyses, telemetry_records)

    print(f"Events detected: {len(events)}")

    print("\nSTEP 7: Saving processing results...")

    with open(
        os.path.join(PROCESSED_DIR, "frame_analysis.json"),
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(frame_analyses, file, indent=4)

    with open(
        os.path.join(PROCESSED_DIR, "events.json"),
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(events, file, indent=4)

    with open(
        os.path.join(PROCESSED_DIR, "tracking_results.json"),
        "w",
        encoding="utf-8"
    ) as file:
        json.dump({
            "total_unique_tracks": len(unique_track_ids),
            "total_tracking_observations": sum(
                len(result["tracked_objects"])
                for result in tracking_results
            ),
            "frames": tracking_results,
            "active_track_summaries": track_summaries
        }, file, indent=4)

    with open(
        os.path.join(PROCESSED_DIR, "geofence_results.json"),
        "w",
        encoding="utf-8"
    ) as file:
        json.dump({
            "zone": {
                "zone_id": "ZONE_001",
                "name": "Restricted Security Perimeter",
                "radius_meters": 20
            },
            "total_observations": len(geofence_results),
            "total_transitions": len(geofence_alerts),
            "results": geofence_results
        }, file, indent=4)

    # Replace previous indexed records only after analysis succeeds.
    if os.path.exists(DATABASE_PATH):
        with sqlite3.connect(DATABASE_PATH) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("DELETE FROM events")
            connection.execute("DELETE FROM frames")

    print("\nSTEP 8: Indexing results in SQLite...")

    index_data(frame_analyses, events)

    print("\n========== PIPELINE COMPLETED ==========")

    return {
        "total_frames": len(frames),
        "analyzed_frames": len(frame_analyses),
        "total_events": len(events),
        "total_tracked_objects": len(unique_track_ids),
        "total_tracking_observations": sum(
            len(result["tracked_objects"])
            for result in tracking_results
        ),
        "total_geofence_observations": len(geofence_results),
        "total_geofence_alerts": len(geofence_alerts),
        "video_duration_seconds": duration,
        "database_path": DATABASE_PATH,
        "tracking_results_path": os.path.join(
            PROCESSED_DIR, "tracking_results.json"
        ),
        "geofence_results_path": os.path.join(
            PROCESSED_DIR, "geofence_results.json"
        )
    }
