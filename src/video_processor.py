
import cv2
import os


def extract_frames(
    video_path,
    output_dir="data/frames",
    sample_interval=1.0
):
    if sample_interval <= 0:
        raise ValueError("Sample interval must be positive")

    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    os.makedirs(output_dir, exist_ok=True)

    capture = cv2.VideoCapture(video_path)

    if not capture.isOpened():
        raise ValueError("Unable to open video")

    fps = capture.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        capture.release()
        raise ValueError("Invalid video FPS")

    frame_interval = max(1, round(fps * sample_interval))

    frames = []
    frame_number = 0
    saved_count = 0

    try:
        while True:
            success, frame = capture.read()

            if not success:
                break

            if frame_number % frame_interval == 0:

                timestamp = frame_number / fps

                frame_id = f"FRAME_{saved_count + 1:04d}"

                image_path = os.path.join(
                    output_dir,
                    f"{frame_id}.jpg"
                )

                if not cv2.imwrite(image_path, frame):
                    raise IOError(f"Could not save {image_path}")

                frames.append({
                    "frame_id": frame_id,
                    "frame_number": frame_number,
                    "timestamp_seconds": round(timestamp, 2),
                    "image_path": image_path
                })

                saved_count += 1

            frame_number += 1

    finally:
        capture.release()

    print(f"Total frames read: {frame_number}")
    print(f"Frames extracted: {saved_count}")

    return frames
