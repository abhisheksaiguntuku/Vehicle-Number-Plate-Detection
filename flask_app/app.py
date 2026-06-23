from flask import Flask, render_template, request

from ultralytics import YOLO

import easyocr
import cv2
import os
import csv
import re

from datetime import datetime

# ------------------------------------
# Flask App
# ------------------------------------

app = Flask(__name__)

# ------------------------------------
# Folders
# ------------------------------------

UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs("../outputs/cropped_plates", exist_ok=True)
os.makedirs("../outputs/detected_images", exist_ok=True)
os.makedirs("../outputs/logs", exist_ok=True)

# ------------------------------------
# Model & OCR
# ------------------------------------

model = YOLO("../models/best.pt")

reader = easyocr.Reader(['en'])

# ------------------------------------
# CSV Log
# ------------------------------------

CSV_FILE = "../outputs/logs/plate_log.csv"

if not os.path.exists(CSV_FILE):

    with open(CSV_FILE, "w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "DateTime",
            "Image",
            "PlateNumber"
        ])

# ------------------------------------
# Plate Correction Function
# ------------------------------------

def correct_indian_plate(plate):

    plate = plate.upper()

    chars = list(plate)

    digit_map = {
        'Z': '2',
        'G': '6',
        'O': '0',
        'I': '1',
        'S': '5',
        'B': '8'
    }

    # Position 2 & 3 should be digits
    for i in [2, 3]:

        if i < len(chars):

            if chars[i] in digit_map:

                chars[i] = digit_map[chars[i]]

    return "".join(chars)

# ------------------------------------
# Home Page
# ------------------------------------

@app.route('/')

def home():

    return render_template("index.html")

# ------------------------------------
# Predict Route
# ------------------------------------

@app.route('/predict', methods=['POST'])

def predict():

    file = request.files['image']

    path = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )

    file.save(path)

    results = model(path)

    img = cv2.imread(path)

    detected_plate = "No Plate Detected"

    count = 0

    for r in results:

        for box in r.boxes:

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )

            cv2.rectangle(
                img,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            crop = img[
                y1:y2,
                x1:x2
            ]

            if crop.size == 0:
                continue

            crop_path = f"../outputs/cropped_plates/plate_{count}.jpg"

            cv2.imwrite(
                crop_path,
                crop
            )

            gray = cv2.cvtColor(
                crop,
                cv2.COLOR_BGR2GRAY
            )

            result = reader.readtext(
                gray
            )

            if len(result) > 0:

                detected_plate = result[0][1]

                detected_plate = re.sub(
                    r'[^A-Z0-9]',
                    '',
                    detected_plate.upper()
                )

                detected_plate = correct_indian_plate(
                    detected_plate
                )

            count += 1

    cv2.imwrite(
        "../outputs/detected_images/result.jpg",
        img
    )

    with open(
        CSV_FILE,
        "a",
        newline=""
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            datetime.now(),
            file.filename,
            detected_plate
        ])

    return render_template(
        "index.html",
        plate=detected_plate
    )

# ------------------------------------
# Run App
# ------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True
    )