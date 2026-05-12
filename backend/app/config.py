import os

# -----------------------------------
# MongoDB
# -----------------------------------
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017"
)

DB_NAME = os.getenv(
    "DB_NAME",
    "surveillance_ai"
)

# -----------------------------------
# Camera Source
# 0 = laptop webcam
# RTSP / IP camera URL also supported
# -----------------------------------
CAMERA_URL = os.getenv(
    "CAMERA_URL",
    "0"
)

# Convert numeric camera index
if CAMERA_URL.isdigit():
    CAMERA_URL = int(CAMERA_URL)

# -----------------------------------
# Grok API
# -----------------------------------
GROK_API_KEY = os.getenv(
    "GROK_API_KEY",
    "YOUR_GROQ_API_KEY"
)

# -----------------------------------
# Surveillance Settings
# -----------------------------------
LOCATION = os.getenv(
    "LOCATION",
    "MIT ADT CLASS"
)

CROWD_THRESHOLD = int(
    os.getenv("CROWD_THRESHOLD", 5)
)

ALERT_COOLDOWN = int(
    os.getenv("ALERT_COOLDOWN", 15)
)