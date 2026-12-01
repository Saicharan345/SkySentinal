
from src.vision_analyzer import VisionAnalyzer
import json

IMAGE_PATH = "data/frames/FRAME_0006.jpg"


def main():

    print("Initializing Gemini Vision...")

    analyzer = VisionAnalyzer()

    print("Analyzing image:", IMAGE_PATH)

    result = analyzer.analyze_frame(IMAGE_PATH)

    print("\n========== AI ANALYSIS ==========")

    print(json.dumps(
        result,
        indent=4
    ))

    print("\nGemini Vision analysis completed!")


if __name__ == "__main__":
    main()
