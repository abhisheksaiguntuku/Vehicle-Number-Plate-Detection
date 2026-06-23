import easyocr
import os
import csv
import re
from datetime import datetime

reader = easyocr.Reader(['en'])

plate_folder = "outputs/cropped_plates"

csv_file = "outputs/logs/plate_log.csv"

if not os.path.exists(csv_file):

    with open(csv_file, "w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "DateTime",
            "Image",
            "PlateNumber"
        ])

for file in os.listdir(plate_folder):

    if not file.lower().endswith(
        (".jpg", ".jpeg", ".png")
    ):
        continue

    path = os.path.join(
        plate_folder,
        file
    )

    result = reader.readtext(path)

    if len(result) == 0:
        continue

    plate = result[0][1]

    plate = re.sub(
        r'[^A-Z0-9]',
        '',
        plate.upper()
    )

    print("Detected:", plate)

    with open(
        csv_file,
        "a",
        newline=""
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            datetime.now(),
            file,
            plate
        ])

print("\nLog Saved Successfully")