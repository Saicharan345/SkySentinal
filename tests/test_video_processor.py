
from src.video_processor import extract_frames
import os


def test_extract_frames():

    frames = extract_frames(
        video_path="data/videos/sample_security.mp4",
        output_dir="data/frames",
        sample_interval=1.0
    )

    assert len(frames) == 15

    assert frames[0]["frame_id"] == "FRAME_0001"

    assert frames[0]["timestamp_seconds"] == 0.0

    assert frames[-1]["timestamp_seconds"] == 14.0

    assert os.path.exists(frames[0]["image_path"])

    print("Frame extraction test passed!")


def test_invalid_video():

    try:
        extract_frames("invalid_video.mp4")
        assert False, "Expected FileNotFoundError"

    except FileNotFoundError:
        print("Invalid video test passed!")
