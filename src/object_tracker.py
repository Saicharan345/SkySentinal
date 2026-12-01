
import math


class ObjectTracker:
    """
    Detection-based object tracker using:
    1. Intersection over Union (IoU)
    2. Center-distance matching

    Coordinates: [xmin, ymin, xmax, ymax]
    """

    def __init__(
        self,
        iou_threshold=0.3,
        max_center_distance=180,
        max_missing_frames=2
    ):

        self.iou_threshold = iou_threshold
        self.max_center_distance = max_center_distance
        self.max_missing_frames = max_missing_frames

        self.tracks = {}

        self.next_ids = {
            "person": 1,
            "vehicle": 1,
            "other": 1
        }

        self.frame_number = 0

    @staticmethod
    def calculate_iou(box_a, box_b):

        ax1, ay1, ax2, ay2 = box_a
        bx1, by1, bx2, by2 = box_b

        x1 = max(ax1, bx1)
        y1 = max(ay1, by1)
        x2 = min(ax2, bx2)
        y2 = min(ay2, by2)

        intersection = (
            max(0, x2 - x1) *
            max(0, y2 - y1)
        )

        area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
        area_b = max(0, bx2 - bx1) * max(0, by2 - by1)

        union = area_a + area_b - intersection

        if union == 0:
            return 0.0

        return intersection / union

    @staticmethod
    def calculate_center_distance(box_a, box_b):

        center_a = (
            (box_a[0] + box_a[2]) / 2,
            (box_a[1] + box_a[3]) / 2
        )

        center_b = (
            (box_b[0] + box_b[2]) / 2,
            (box_b[1] + box_b[3]) / 2
        )

        return math.dist(center_a, center_b)

    @staticmethod
    def normalized_to_pixels(bbox, image_width, image_height):

        ymin, xmin, ymax, xmax = bbox

        return [
            max(0, min(round(xmin * image_width / 1000), image_width)),
            max(0, min(round(ymin * image_height / 1000), image_height)),
            max(0, min(round(xmax * image_width / 1000), image_width)),
            max(0, min(round(ymax * image_height / 1000), image_height))
        ]

    def update(self, analysis, timestamp, image_width, image_height):

        self.frame_number += 1

        detections = []

        # Convert Gemini detections into pixel coordinates.
        for obj in analysis.get("objects", []):

            bbox = obj.get("bounding_box_2d")

            if bbox is None:
                continue

            category = obj.get("category", "other").lower()

            if category not in self.next_ids:
                category = "other"

            pixel_box = self.normalized_to_pixels(
                bbox,
                image_width,
                image_height
            )

            if (
                pixel_box[2] <= pixel_box[0]
                or pixel_box[3] <= pixel_box[1]
            ):
                continue

            detections.append({
                "category": category,
                "description": obj.get("description", ""),
                "color": obj.get("color", "unknown"),
                "bounding_box": pixel_box
            })

        # Mark previous tracks as temporarily missing.
        for track in self.tracks.values():

            track["observed_this_frame"] = False
            track["frames_missing"] += 1

        used_track_ids = set()

        # Associate new detections with existing tracks.
        for detection in detections:

            best_track_id = None
            best_score = float("inf")

            for track_id, track in self.tracks.items():

                if track_id in used_track_ids:
                    continue

                if track["category"] != detection["category"]:
                    continue

                iou = self.calculate_iou(
                    detection["bounding_box"],
                    track["bounding_box"]
                )

                distance = self.calculate_center_distance(
                    detection["bounding_box"],
                    track["bounding_box"]
                )

                # First preference: overlapping bounding boxes.
                if iou >= self.iou_threshold:

                    score = -iou

                # Second preference: nearby object centers.
                elif distance <= self.max_center_distance:

                    score = 1 + (
                        distance / self.max_center_distance
                    )

                else:
                    continue

                if score < best_score:

                    best_score = score
                    best_track_id = track_id

            if best_track_id is not None:

                track = self.tracks[best_track_id]

                track["bounding_box"] = detection["bounding_box"]
                track["last_seen"] = timestamp
                track["observations"] += 1
                track["frames_missing"] = 0
                track["observed_this_frame"] = True

                used_track_ids.add(best_track_id)

                detection["track_id"] = best_track_id

            else:

                # Create a new track when no suitable match exists.
                category = detection["category"]

                new_id = (
                    f"{category.upper()}_"
                    f"{self.next_ids[category]:03d}"
                )

                self.next_ids[category] += 1

                self.tracks[new_id] = {
                    "track_id": new_id,
                    "category": category,
                    "bounding_box": detection["bounding_box"],
                    "first_seen": timestamp,
                    "last_seen": timestamp,
                    "observations": 1,
                    "frames_missing": 0,
                    "observed_this_frame": True
                }

                used_track_ids.add(new_id)

                detection["track_id"] = new_id

            detection["timestamp"] = timestamp

        # Remove tracks that exceed the missing-frame limit.
        expired_tracks = [
            track_id
            for track_id, track in self.tracks.items()
            if track["frames_missing"] > self.max_missing_frames
        ]

        for track_id in expired_tracks:
            del self.tracks[track_id]

        return detections

    def get_track_summary(self):

        return [
            {
                "track_id": track["track_id"],
                "category": track["category"],
                "first_seen": track["first_seen"],
                "last_seen": track["last_seen"],
                "observations": track["observations"],
                "bounding_box": track["bounding_box"]
            }
            for track in self.tracks.values()
        ]
