
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


class VisionAnalyzer:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY missing. Configure your .env file."
            )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        self.client = genai.Client(api_key=api_key)

    def analyze_frame(self, image_path):

        if not os.path.isfile(image_path):
            raise FileNotFoundError(image_path)

        extension = os.path.splitext(image_path)[1].lower()

        mime_types = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png"
        }

        if extension not in mime_types:
            raise ValueError("Unsupported image format")

        with open(image_path, "rb") as image_file:
            image_bytes = image_file.read()

        prompt = """
        You are a visual analyst for a drone security monitoring system.

        Analyze the supplied security camera frame.

        Identify only objects and activities that are visually supported.

        Return valid JSON with this exact structure:

        {
            "objects": [
                {
                    "category": "vehicle or person or other",
                    "description": "visible description",
                    "color": "visible color or unknown",
                    "bounding_box_2d": [ymin, xmin, ymax, xmax]
                }
            ],
            "activities": [
                "observed activity"
            ],
            "location": "visible scene location or unknown",
            "security_relevance": "normal or suspicious or unknown",
            "summary": "short frame description"
        }

        Bounding box instructions:
        - Provide a bounding box for every detected object.
        - Coordinates must be integers from 0 to 1000.
        - Use the order [ymin, xmin, ymax, xmax].
        - Coordinates are normalized relative to the image dimensions.
        - The box must tightly cover the visible object.
        - ymin must be smaller than ymax.
        - xmin must be smaller than xmax.
        - Do not invent bounding boxes.
        - If an object cannot be located reliably, use null.

        General rules:
        - Do not invent objects.
        - Empty objects and activities arrays are acceptable.
        - Do not infer identity.
        - Do not assume suspicious behavior without visual evidence.
        - Return JSON only.
        """

        response = self.client.models.generate_content(
            model=self.model,
            contents=[
                types.Part.from_text(text=prompt),
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=mime_types[extension]
                )
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response")

        try:
            result = json.loads(response.text)
        except json.JSONDecodeError as error:
            raise ValueError(
                "Gemini returned invalid JSON"
            ) from error

        required_fields = {
            "objects",
            "activities",
            "location",
            "security_relevance",
            "summary"
        }

        if not isinstance(result, dict):
            raise ValueError("Expected a JSON object")

        if not required_fields.issubset(result.keys()):
            raise ValueError(
                "Gemini response missing required fields"
            )

        if not isinstance(result["objects"], list):
            raise ValueError("Objects must be a list")

        if not isinstance(result["activities"], list):
            raise ValueError("Activities must be a list")

        # Validate object information and bounding boxes.
        for obj in result["objects"]:

            if not isinstance(obj, dict):
                raise ValueError("Each detected object must be a JSON object")

            if "category" not in obj:
                raise ValueError("Detected object missing category")

            if "bounding_box_2d" not in obj:
                obj["bounding_box_2d"] = None

            bbox = obj["bounding_box_2d"]

            if bbox is not None:

                if not isinstance(bbox, list) or len(bbox) != 4:
                    raise ValueError("Invalid bounding box format")

                if not all(
                    isinstance(value, int) and not isinstance(value, bool)
                    for value in bbox
                ):
                    raise ValueError("Bounding box coordinates must be integers")

                ymin, xmin, ymax, xmax = bbox

                if not all(0 <= value <= 1000 for value in bbox):
                    raise ValueError("Bounding box coordinates must be between 0 and 1000")

                if ymin >= ymax or xmin >= xmax:
                    raise ValueError("Invalid bounding box dimensions")

        return result
