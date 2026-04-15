from pymongo import MongoClient
from dotenv import load_dotenv
import os
from datetime import datetime
from utils import log_event

load_dotenv()

# --- MongoDB Connection ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/SmartMallAI")
DB_NAME = "SmartMallAI"
COLLECTION_NAME = "visitors"

# --- Connect to Database ---
def get_db_connection():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    return db[COLLECTION_NAME]


# --- Insert visitor analysis result ---
def insert_visitor_data(person_count, people_data, predicted_time, parking_slot):
    """
    Inserts a full visitor record into MongoDB.
    """
    db = get_db_connection()

    record = {
        "timestamp": datetime.now(),
        "person_count": person_count,
        "people": people_data,
        "predicted_shopping_time": predicted_time,
        "assigned_parking_slot": parking_slot["slot_number"],
        "zone": parking_slot["zone"]
    }

    result = db.insert_one(record)
    log_event("DB_INSERT", f"Visitor data inserted with ID {result.inserted_id}")
    return str(result.inserted_id)


# --- Retrieve all visitor data ---
def get_all_visitors(limit=50):
    """
    Retrieves recent visitor records for dashboard display.
    """
    db = get_db_connection()
    records = db.find().sort("timestamp", -1).limit(limit)
    return list(records)


# --- Export dataset for retraining ---
def export_dataset(csv_path="data/exported_dataset.csv"):
    """
    Exports simplified data from MongoDB for model retraining.
    """
    import pandas as pd
    db = get_db_connection()
    records = list(db.find())

    if not records:
        log_event("DB_EXPORT", "No records found in MongoDB.")
        return None

    rows = []
    for r in records:
        emotions = [p.get("emotion", "neutral") for p in r.get("people", [])]
        ages = [p.get("age", 0) for p in r.get("people", [])]
        genders = [p.get("gender", "") for p in r.get("people", [])]

        avg_age = sum(ages) / len(ages) if ages else 0
        male_count = genders.count("Male")
        female_count = genders.count("Female")
        dominant_emotion = max(set(emotions), key=emotions.count) if emotions else "neutral"

        rows.append({
            "person_count": r["person_count"],
            "avg_age": avg_age,
            "male_count": male_count,
            "female_count": female_count,
            "dominant_emotion": dominant_emotion,
            "shopping_time_minutes": r["predicted_shopping_time"]
        })

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    df.to_csv(csv_path, index=False)
    log_event("DB_EXPORT", f"Exported {len(df)} records to {csv_path}")
    return csv_path


# --- For testing only ---
# if __name__ == "__main__":
#     sample_people = [
#         {"age": 25, "gender": "Male", "emotion": "happy"},
#         {"age": 30, "gender": "Female", "emotion": "neutral"}
#     ]
#     slot = {"slot_number": 155, "zone": "Near Entrance"}
#     insert_visitor_data(2, sample_people, 45.5, slot)

#     records = get_all_visitors()
#     print(f"Fetched {len(records)} recent visitors.")
