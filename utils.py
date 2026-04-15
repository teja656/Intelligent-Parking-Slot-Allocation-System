import random
import logging
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# --- Logging Setup ---
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "app.log")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# --- Parking Slot Allocator ---
def assign_parking_slot(predicted_time):
    """
    Assigns parking slots based on predicted shopping time.
    1–200  : near entrance (short stay)
    201–700: mid zone (medium stay)
    701–1000: far zone (long stay)
    """
    if predicted_time <= 30:
        slot = random.randint(1, 200)
        zone = "Near Entrance"
    elif predicted_time <= 90:
        slot = random.randint(201, 700)
        zone = "Mid Zone"
    else:
        slot = random.randint(701, 1000)
        zone = "Far Zone"

    logging.info(f"Assigned parking slot {slot} ({zone}) for predicted time {predicted_time} mins")
    return {"slot_number": slot, "zone": zone}


# --- Helper: log events ---
def log_event(event_type, message):
    """
    Writes a standardized log entry.
    """
    log_msg = f"[{event_type}] {message}"
    print(log_msg)  # also print to console
    logging.info(log_msg)


# --- Helper: current timestamp ---
def get_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# --- Helper: readable duration ---
def format_time(minutes):
    """
    Converts time in minutes to 'Xh Ym' format
    """
    h = int(minutes // 60)
    m = int(minutes % 60)
    return f"{h}h {m}m" if h > 0 else f"{m} minutes"


# Test when running directly
if __name__ == "__main__":
    test_time = random.choice([20, 60, 120])
    slot = assign_parking_slot(test_time)
    print(f"For shopping time {test_time} mins → Slot {slot['slot_number']} ({slot['zone']})")
    log_event("TEST", f"Simulated parking slot allocation successful.")
