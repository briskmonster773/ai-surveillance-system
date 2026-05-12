import cv2
from datetime import datetime, timedelta

from app.config import CAMERA_URL, LOCATION, CROWD_THRESHOLD, ALERT_COOLDOWN
from app.detectors.crowd import detect_people
from app.detectors.face import compare_faces
from app.detectors.plate import detect_plate
from app.db import alerts_collection

cap = cv2.VideoCapture(CAMERA_URL)

last_crowd_alert = datetime.min
last_face_alert = datetime.min
last_plate_alert = datetime.min


def can_send(last_time):
    return (datetime.now() - last_time) > timedelta(seconds=ALERT_COOLDOWN)


def save_alert(data):
    """Save alert to MongoDB with better error handling"""
    try:
        # Ensure time is properly formatted
        if 'time' in data and isinstance(data['time'], datetime):
            data['time'] = data['time']
        
        result = alerts_collection.insert_one(data)
        print(f"✅ Saved {data['type']} - ID: {result.inserted_id}")
        return True
    except Exception as e:
        print(f"❌ Mongo Error ({data.get('type', 'unknown')}): {e}")
        return False


def reconnect_camera():
    global cap
    cap.release()
    cap = cv2.VideoCapture(CAMERA_URL)


def process_frame(frame):
    global last_crowd_alert, last_face_alert, last_plate_alert

    count = detect_people(frame)
    matched_face = compare_faces(frame)
    matched_plate = detect_plate(frame)

    cv2.putText(
        frame,
        f"People: {count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    # Crowd Alert
    if count > CROWD_THRESHOLD:
        cv2.putText(
            frame,
            "OVERCROWD",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 165, 255),
            2
        )

        if can_send(last_crowd_alert):
            success = save_alert({
                "type": "crowd",
                "count": count,
                "location": LOCATION,
                "severity": "medium",
                "description": "Overcrowding detected",
                "time": datetime.now()
            })
            if success:
                last_crowd_alert = datetime.now()

    # Face Alert
    if matched_face:
        cv2.putText(
            frame,
            "TARGET FACE FOUND",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            2
        )

        if can_send(last_face_alert):
            success = save_alert({
                "type": "face_match",
                "location": LOCATION,
                "severity": "high",
                "description": "Target person detected by facial recognition camera.",
                "time": datetime.now()
            })

            if success:
                last_face_alert = datetime.now()

    # Plate Alert
    if matched_plate:
        cv2.putText(
            frame,
            matched_plate,
            (20, 160),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 0, 0),
            2
        )

        if can_send(last_plate_alert):
            success = save_alert({
                "type": "vehicle_match",
                "plate": matched_plate,
                "location": LOCATION,
                "severity": "critical",
                "description": f"Vehicle {matched_plate} detected",
                "time": datetime.now()
            })
            if success:
                last_plate_alert = datetime.now()

    return frame


# Browser stream only
def generate_frames():
    global cap

    while True:
        success, frame = cap.read()

        if not success:
            reconnect_camera()
            continue

        frame = process_frame(frame)

        _, buffer = cv2.imencode(".jpg", frame)

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            buffer.tobytes() +
            b'\r\n'
        )
