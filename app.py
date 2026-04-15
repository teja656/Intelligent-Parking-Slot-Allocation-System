from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import os
from dotenv import load_dotenv

from yolo_detector import detect_people
from face_analysis import analyze_faces
from ml_model import predict_shopping_time, train_model
from db_manager import insert_visitor_data, get_all_visitors
from utils import assign_parking_slot, log_event, get_timestamp

load_dotenv()

# --- Flask Setup ---
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.getenv("UPLOAD_FOLDER", "static/uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

# --- Helper Function ---
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# --- Home Route ---
@app.route("/")
def index():
    visitors = get_all_visitors(limit=10)
    return render_template("index.html", visitors=visitors)


# --- Upload & Analyze Route ---
@app.route("/analyze", methods=["POST"])
def analyze_image():
    if "image" not in request.files:
        return "No file part", 400

    file = request.files["image"]
    if file.filename == "":
        return "No selected file", 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        image_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        file.save(image_path)

        log_event("UPLOAD", f"Received image: {filename}")

        # 1️⃣ Detect people using YOLO
        detection_result = detect_people(image_path)
        person_count = detection_result["count"]
        detections = detection_result["detections"]

        # 2️⃣ Analyze faces using DeepFace
        people_data = analyze_faces(image_path, detections)

        # If DeepFace detects fewer faces than people → fill in blanks
        while len(people_data) < person_count:
            people_data.append({
                "age": 0,
                "gender": "Unknown",
                "emotion": "neutral",
                "emotion_confidence": 0
            })

        # 3️⃣ Prepare aggregated features for ML prediction
        if people_data:
            avg_age = sum([p["age"] for p in people_data if p["age"] > 0]) / len(people_data)
            male_count = sum([1 for p in people_data if p["gender"].lower().startswith("m")])
            female_count = sum([1 for p in people_data if p["gender"].lower().startswith("f")])
            emotions = [p["emotion"] for p in people_data]
            dominant_emotion = max(set(emotions), key=emotions.count)
        else:
            avg_age, male_count, female_count, dominant_emotion = 0, 0, 0, "neutral"

        # 4️⃣ Predict shopping time using ML model
        predicted_time = predict_shopping_time(
            person_count, avg_age, male_count, female_count, dominant_emotion
        )

        # 5️⃣ Assign parking slot
        parking_slot = assign_parking_slot(predicted_time)

        # 6️⃣ Store in MongoDB
        record_id = insert_visitor_data(person_count, people_data, predicted_time, parking_slot)

        log_event(
            "ANALYSIS",
            f"Image {filename}: {person_count} people, Predicted {predicted_time} min, Slot {parking_slot['slot_number']}"
        )

        # 7️⃣ Render results page
        return render_template(
            "results.html",
            image_path=image_path,
            annotated_path=detection_result["annotated_path"],
            person_count=person_count,
            people=people_data,
            predicted_time=predicted_time,
            parking_slot=parking_slot,
            record_id=record_id,
            timestamp=get_timestamp()
        )

    return redirect(url_for("index"))


# --- Train Model Manually (Optional) ---
@app.route("/train")
def train_model_route():
    model, _ = train_model()
    log_event("MODEL", "Model retrained successfully.")
    return "Model retrained successfully!"


# --- Run App ---
if __name__ == "__main__":
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    app.run(debug=True)
