
import json
import os
import time

from src.vision_analyzer import VisionAnalyzer
from src.video_processor import extract_frames


VIDEO_PATH = "data/videos/sample_security.mp4"
OUTPUT_PATH = "data/processed/frame_analysis.json"

# Start with 3 frames to control API usage.
MAX_FRAMES = 3


def main():

    print("Starting SkySentinel frame analysis...")

    frames = extract_frames(
        video_path=VIDEO_PATH,
        output_dir="data/frames",
        sample_interval=1.0
    )

    selected_frames = frames[:MAX_FRAMES]

    analyzer = VisionAnalyzer()

    results = []

    for index, frame in enumerate(selected_frames):

        print(
            f"\nAnalyzing {frame['frame_id']} "
            f"({index + 1}/{len(selected_frames)})"
        )

        try:
            analysis = analyzer.analyze_frame(
                frame["image_path"]
            )

            results.append({
                "frame_id": frame["frame_id"],
                "timestamp_seconds": frame["timestamp_seconds"],
                "image_path": frame["image_path"],
                "analysis": analysis
            })

            print("Analysis successful!")

        except Exception as error:
            print(f"Analysis failed: {error}")

        if index < len(selected_frames) - 1:
            time.sleep(2)

    os.makedirs(
        os.path.dirname(OUTPUT_PATH),
        exist_ok=True
    )

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\n========== COMPLETED ==========")
    print(f"Frames analyzed successfully: {len(results)}")
    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
