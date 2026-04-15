import pandas as pd
import numpy as np
import os
import pickle
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from dotenv import load_dotenv

load_dotenv()

DATA_PATH = os.getenv("DATASET_PATH", "data/synthetic_dataset.csv")
MODEL_PATH = os.getenv("MODEL_PATH", "models/rf_model.pkl")

# Train model from dataset
def train_model():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    # Encode emotion text → numbers
    le = LabelEncoder()
    df["emotion_code"] = le.fit_transform(df["dominant_emotion"])

    X = df[["person_count", "avg_age", "male_count", "female_count", "emotion_code"]]
    y = df["shopping_time_minutes"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    print(f"Model trained. Mean Absolute Error: {mae:.2f} minutes")

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump({"model": model, "label_encoder": le}, f)

    return model, le


# Predict shopping time for new input
def predict_shopping_time(person_count, avg_age, male_count, female_count, emotion, model_path=MODEL_PATH):
    if not os.path.exists(model_path):
        print("No trained model found. Training now...")
        train_model()

    with open(model_path, "rb") as f:
        data = pickle.load(f)

    model = data["model"]
    le = data["label_encoder"]

    emotion_code = le.transform([emotion])[0] if emotion in le.classes_ else 0
    features = np.array([[person_count, avg_age, male_count, female_count, emotion_code]])
    predicted_time = model.predict(features)[0]
    return round(predicted_time, 2)


if __name__ == "__main__":
    # For standalone testing
    model, le = train_model()
    test = predict_shopping_time(3, 27.5, 2, 1, "happy")
    print("Predicted shopping time:", test, "minutes")
