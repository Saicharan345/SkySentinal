
import cv2
import numpy as np
import os

# Create output directory
OUTPUT_DIR = "data/videos"
os.makedirs(OUTPUT_DIR, exist_ok=True)

VIDEO_PATH = os.path.join(OUTPUT_DIR, "sample_security.mp4")

# Video configuration
WIDTH = 640
HEIGHT = 480
FPS = 10
DURATION = 15

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
video = cv2.VideoWriter(
    VIDEO_PATH,
    fourcc,
    FPS,
    (WIDTH, HEIGHT)
)

if not video.isOpened():
    raise RuntimeError("Could not create sample video")

for frame_number in range(FPS * DURATION):

    frame = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)

    # Draw property background
    frame[:] = (55, 65, 55)

    # Property building
    cv2.rectangle(
        frame, (180, 70), (470, 240),
        (150, 150, 150), -1
    )

    # Main gate
    cv2.rectangle(
        frame, (0, 280), (640, 300),
        (100, 100, 100), -1
    )

    cv2.putText(
        frame,
        "SKYSENTINEL - SECURITY CAMERA",
        (90, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    # Simulated moving vehicle
    if 20 <= frame_number <= 100:
        car_x = min(600, 20 + (frame_number - 20) * 5)

        cv2.rectangle(
            frame,
            (car_x, 320),
            (car_x + 65, 360),
            (255, 0, 0),
            -1
        )

        cv2.circle(frame, (car_x + 15, 365), 10, (0, 0, 0), -1)
        cv2.circle(frame, (car_x + 50, 365), 10, (0, 0, 0), -1)

        cv2.putText(
            frame,
            "VEHICLE",
            (car_x, 310),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (255, 255, 255),
            1
        )

    # Simulated person
    if 50 <= frame_number <= 130:

        person_x = 120

        cv2.circle(
            frame, (person_x, 230), 12,
            (220, 220, 220), -1
        )

        cv2.line(
            frame, (person_x, 242), (person_x, 280),
            (0, 255, 255), 5
        )

        cv2.line(
            frame, (person_x, 250), (person_x - 15, 270),
            (0, 255, 255), 4
        )

        cv2.line(
            frame, (person_x, 250), (person_x + 15, 270),
            (0, 255, 255), 4
        )

        cv2.putText(
            frame,
            "PERSON",
            (person_x - 35, 210),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

    # Frame counter
    cv2.putText(
        frame,
        f"Frame: {frame_number}",
        (20, 450),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        1
    )

    video.write(frame)

video.release()

print("Sample security video created successfully!")
print(f"Video location: {VIDEO_PATH}")
print(f"Duration: {DURATION} seconds")
print(f"FPS: {FPS}")
