from ultralytics import YOLO

# Load once
model = YOLO("yolov8n.pt")

PERSON_CLASS_ID = 0
CONFIDENCE_THRESHOLD = 0.45


def detect_people(frame):
    results = model(frame, verbose=False)

    people_count = 0

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])

            if cls == PERSON_CLASS_ID and conf > CONFIDENCE_THRESHOLD:
                people_count += 1

    return people_count