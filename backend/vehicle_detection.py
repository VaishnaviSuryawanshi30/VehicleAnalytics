
from pathlib import Path
import cv2
from ultralytics import YOLO
from backend.database import get_connection

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

VIDEO_PATH = PROJECT_DIR / "videos" / "traffic.mp4"
OUTPUT_PATH = PROJECT_DIR / "videos" / "vehicle_output.mp4"

VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

CONFIDENCE = 0.35
IOU_THRESHOLD = 0.30
MAX_MISSED_FRAMES = 15


# ==========================================
# 2. VEHICLE COLOUR CLASSIFICATION
# ==========================================

def classify_color(frame, box):

    x1, y1, x2, y2 = box
    height, width = frame.shape[:2]

    x1 = max(0, min(x1, width))
    x2 = max(0, min(x2, width))
    y1 = max(0, min(y1, height))
    y2 = max(0, min(y2, height))

    box_width = x2 - x1
    box_height = y2 - y1

    if box_width <= 0 or box_height <= 0:
        return "Unknown"

    crop = frame[
        y1 + int(box_height * 0.25):
        y2 - int(box_height * 0.25),
        x1 + int(box_width * 0.20):
        x2 - int(box_width * 0.20)
    ]

    if crop.size == 0:
        return "Unknown"

    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)

    h = float(hsv[:, :, 0].mean())
    s = float(hsv[:, :, 1].mean())
    v = float(hsv[:, :, 2].mean())

    if v < 55:
        return "Black"

    if s < 40:
        return "White" if v > 180 else "Gray"

    if h < 10 or h >= 170:
        return "Red"

    if h < 22:
        return "Orange"

    if h < 35:
        return "Yellow"

    if h < 85:
        return "Green"

    if h < 130:
        return "Blue"

    return "Purple"


# ==========================================
# 3. SIMPLE VEHICLE TRACKER
# ==========================================

class SimpleTracker:

    def __init__(self):
        self.tracks = {}
        self.next_id = 1

    def iou(self, box1, box2):

        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])

        intersection = (
            max(0, x2 - x1) *
            max(0, y2 - y1)
        )

        area1 = (
            (box1[2] - box1[0]) *
            (box1[3] - box1[1])
        )

        area2 = (
            (box2[2] - box2[0]) *
            (box2[3] - box2[1])
        )

        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0

    def update(self, detections):

        for track in self.tracks.values():
            track["missed"] += 1

        used_ids = set()
        assignments = []

        for detection in detections:

            best_id = None
            best_iou = 0

            for vehicle_id, track in self.tracks.items():

                if vehicle_id in used_ids:
                    continue

                score = self.iou(
                    detection["box"],
                    track["box"]
                )

                if score > best_iou:
                    best_iou = score
                    best_id = vehicle_id

            if best_id is not None and best_iou >= IOU_THRESHOLD:

                vehicle_id = best_id

                self.tracks[vehicle_id]["box"] = detection["box"]
                self.tracks[vehicle_id]["missed"] = 0
                self.tracks[vehicle_id]["class"] = detection["class"]

            else:

                vehicle_id = self.next_id
                self.next_id += 1

                self.tracks[vehicle_id] = {
                    "box": detection["box"],
                    "missed": 0,
                    "class": detection["class"]
                }

            used_ids.add(vehicle_id)
            assignments.append((vehicle_id, detection))

        self.tracks = {
            vehicle_id: track
            for vehicle_id, track in self.tracks.items()
            if track["missed"] <= MAX_MISSED_FRAMES
        }

        return assignments


# ==========================================
# 4. MAIN PROGRAM
# ==========================================

def main():

    if not VIDEO_PATH.exists():
        raise FileNotFoundError(
            f"Video not found: {VIDEO_PATH}"
        )

    print("Loading YOLO model...")

    model = YOLO("yolo11n.pt")
    tracker = SimpleTracker()

    capture = cv2.VideoCapture(str(VIDEO_PATH))

    if not capture.isOpened():
        raise RuntimeError("Could not open traffic video.")

    fps = capture.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        fps = 25.0

    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    writer = cv2.VideoWriter(
        str(OUTPUT_PATH),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():
        capture.release()
        raise RuntimeError("Could not create output video.")

    # ======================================
    # 5. DATABASE CONNECTION
    # ======================================

    conn = None
    cursor = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        print("PostgreSQL database connected!")

        # ======================================
        # 6. LINE CROSSING CONFIGURATION
        # ======================================

        LINE_Y = height // 2

        previous_centers = {}
        counted_vehicle_ids = set()

        downward_count = 0
        upward_count = 0

        frame_count = 0

        print("Starting vehicle detection and counting...")

        # ======================================
        # 7. PROCESS VIDEO
        # ======================================

        while True:

            success, frame = capture.read()

            if not success:
                break

            result = model.predict(
                frame,
                classes=list(VEHICLE_CLASSES.keys()),
                conf=CONFIDENCE,
                verbose=False
            )[0]

            detections = []

            if result.boxes is not None:

                for box in result.boxes:

                    coordinates = box.xyxy[0].cpu().tolist()
                    class_id = int(box.cls[0].item())

                    detections.append({
                        "box": [int(v) for v in coordinates],
                        "class": VEHICLE_CLASSES[class_id]
                    })

            tracked = tracker.update(detections)

            # ==================================
            # 8. VEHICLE TRACKING AND COUNTING
            # ==================================

            for vehicle_id, detection in tracked:

                x1, y1, x2, y2 = detection["box"]

                vehicle_name = detection["class"]

                color_name = classify_color(
                    frame,
                    detection["box"]
                )

                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2

                if vehicle_id in previous_centers:

                    previous_y = previous_centers[vehicle_id]

                    if vehicle_id not in counted_vehicle_ids:

                        direction = None

                        if previous_y < LINE_Y <= center_y:

                            downward_count += 1
                            direction = "Downward"

                        elif previous_y > LINE_Y >= center_y:

                            upward_count += 1
                            direction = "Upward"

                        # Save crossing event in PostgreSQL

                        if direction is not None:

                            counted_vehicle_ids.add(vehicle_id)

                            try:

                                cursor.execute(
                                    """
                                    INSERT INTO vehicle_events
                                    (
                                        vehicle_id,
                                        vehicle_type,
                                        vehicle_color,
                                        direction
                                    )
                                    VALUES (%s, %s, %s, %s)
                                    """,
                                    (
                                        vehicle_id,
                                        vehicle_name,
                                        color_name,
                                        direction
                                    )
                                )

                                conn.commit()

                                print(
                                    f"Vehicle {vehicle_id}: "
                                    f"{vehicle_name}, "
                                    f"{color_name}, "
                                    f"{direction} crossing saved!"
                                )

                            except Exception as db_error:

                                conn.rollback()

                                print(
                                    "Database insertion failed:",
                                    db_error
                                )

                previous_centers[vehicle_id] = center_y

                # Draw bounding box

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                # Draw vehicle label

                label = (
                    f"ID {vehicle_id} - "
                    f"{vehicle_name} - "
                    f"{color_name}"
                )

                cv2.putText(
                    frame,
                    label,
                    (x1, max(20, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            # ======================================
            # 9. DRAW COUNTING LINE AND TOTALS
            # ======================================

            cv2.line(
                frame,
                (0, LINE_Y),
                (width, LINE_Y),
                (0, 0, 255),
                3
            )

            cv2.putText(
                frame,
                "VEHICLE COUNTING LINE",
                (10, max(25, LINE_Y - 12)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2
            )

            cv2.rectangle(
                frame,
                (10, 10),
                (350, 105),
                (0, 0, 0),
                -1
            )

            cv2.putText(
                frame,
                f"Downward: {downward_count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Upward: {upward_count}",
                (20, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2
            )

            total_count = downward_count + upward_count

            cv2.putText(
                frame,
                f"Total: {total_count}",
                (20, 98),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            writer.write(frame)

            frame_count += 1

            if frame_count % 30 == 0:

                print(
                    f"Frames: {frame_count} | "
                    f"Downward: {downward_count} | "
                    f"Upward: {upward_count}"
                )

        # ======================================
        # 10. FINAL SUMMARY
        # ======================================

        print("\nVehicle analytics completed!")

        print("Frames processed:", frame_count)
        print("Downward count:", downward_count)
        print("Upward count:", upward_count)
        print("Total vehicles crossed:", downward_count + upward_count)
        print("Output saved:", OUTPUT_PATH)

    finally:

        capture.release()
        writer.release()

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()

        print("PostgreSQL connection closed.")


if __name__ == "__main__":
    main()
