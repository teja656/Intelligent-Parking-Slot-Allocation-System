import cv2
import os
from deepface import DeepFace
from utils import log_event
from mtcnn import MTCNN
import numpy as np

# Initialize MTCNN face detector
detector = MTCNN()

def analyze_faces(image_path, detections=None):
    """
    Analyzes faces in the given image.
    
    Args:
        image_path (str): Path to the image.
        detections (list): Optional list of YOLO bounding boxes to crop people regions.
    
    Returns:
        list of dicts: Each dict contains {age, gender, emotion}
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    img = cv2.imread(image_path)
    people_data = []

    # If YOLO detections provided → crop each region
    if detections:
        faces = []
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            crop = img[y1:y2, x1:x2]
            if crop.size > 0:
                faces.append(crop)
    else:
        # No YOLO → detect faces in the whole image
        faces = [img]

    # Analyze each face region
    for i, face in enumerate(faces):
        try:
            result = DeepFace.analyze(
                face,
                actions=["age", "gender", "emotion"],
                enforce_detection=False,
                detector_backend="mtcnn"
            )[0]

            person_data = {
                "age": int(result["age"]),
                "gender": result["dominant_gender"],
                "emotion": result["dominant_emotion"],
                "emotion_confidence": result["emotion"][result["dominant_emotion"]],
            }
            people_data.append(person_data)
        except Exception as e:
            log_event("FACE_ANALYSIS_ERROR", f"Error analyzing face {i}: {e}")
            continue

    log_event("FACE_ANALYSIS", f"Analyzed {len(people_data)} faces from {os.path.basename(image_path)}")
    return people_data


# Standalone test
if __name__ == "__main__":
    test_image = "static/uploads/sample.jpg"  # Add a sample face image here
    if os.path.exists(test_image):
        # Example without YOLO detections
        results = analyze_faces(test_image)
        print(f"Detected and analyzed {len(results)} faces.")
        for i, p in enumerate(results, start=1):
            print(f"Person {i} → Age: {p['age']}, Gender: {p['gender']}, Emotion: {p['emotion']}")
    else:
        print("Please add a test image in static/uploads/sample.jpg")
