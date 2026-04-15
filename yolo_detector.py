from ultralytics import YOLO
import cv2
import os
import numpy as np
from utils import log_event

# Path to YOLO model (downloads automatically if not present)
MODEL_NAME = "yolov8n.pt"  # lightweight, fast; you can change to 'yolov8m.pt' for higher accuracy

# Initialize YOLO once
yolo_model = YOLO(MODEL_NAME)

def detect_people(image_path, save_annotated=True):
    """
    Detects all people in an image using YOLOv8.

    Args:
        image_path (str): Path to uploaded image.
        save_annotated (bool): Whether to save annotated output with bounding boxes.

    Returns:
        dict: {
            "count": int,
            "detections": [ {"bbox": [x1, y1, x2, y2]}, ... ],
            "annotated_path": "path/to/saved/image"
        }
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Run YOLO inference
    results = yolo_model(image_path, conf=0.45)
    detections = []

    # Process detections
    img = cv2.imread(image_path)
    for result in results:
        boxes = result.boxes.xyxy.cpu().numpy()
        cls = result.boxes.cls.cpu().numpy()

        for i, box in enumerate(boxes):
            # Check if detection is a person (class 0 in COCO dataset)
            if int(cls[i]) == 0:
                x1, y1, x2, y2 = map(int, box)
                detections.append({"bbox": [x1, y1, x2, y2]})
                # Draw box if saving
                if save_annotated:
                    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

    # Save annotated image if requested
    annotated_path = None
    if save_annotated:
        annotated_dir = os.path.join("static", "uploads", "annotated")
        os.makedirs(annotated_dir, exist_ok=True)
        annotated_path = os.path.join(annotated_dir, os.path.basename(image_path))
        cv2.imwrite(annotated_path, img)

    person_count = len(detections)
    log_event("YOLO", f"Detected {person_count} people in {os.path.basename(image_path)}")

    return {
        "count": person_count,
        "detections": detections,
        "annotated_path": annotated_path
    }


# For standalone testing
if __name__ == "__main__":
    test_image = "static/uploads/sample.jpg"  # replace with an existing image
    if os.path.exists(test_image):
        output = detect_people(test_image)
        print(f"Detected {output['count']} people.")
        print(f"Annotated image saved at: {output['annotated_path']}")
    else:
        print("No test image found in static/uploads/. Add one and re-run.")
