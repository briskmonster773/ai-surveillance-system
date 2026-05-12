import easyocr
import re

reader = easyocr.Reader(["en"], gpu=False)

target_plate = None
MIN_CONFIDENCE = 0.40


def clean_plate(text):
    return re.sub(r"[^A-Z0-9]", "", text.upper())


def set_target_plate(number):
    global target_plate
    target_plate = clean_plate(number)


def detect_plate(frame):
    global target_plate

    try:
        results = reader.readtext(frame)

        for _, text, conf in results:
            if float(conf) < MIN_CONFIDENCE:
                continue

            plate = clean_plate(text)

            # Typical min length
            if len(plate) >= 6:

                if target_plate and plate == target_plate:
                    print("Matched Plate:", plate)
                    return plate

        return None

    except Exception as e:
        print("Plate OCR Error:", e)
        return None