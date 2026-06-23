from ultralytics import YOLO
import cv2
import os

model = YOLO("models/best.pt")

image_path = "test_images/car1.jpg"

results = model(image_path)

img = cv2.imread(image_path)

os.makedirs("outputs/detected_images", exist_ok=True)
os.makedirs("outputs/cropped_plates", exist_ok=True)

count = 0

for r in results:

    for box in r.boxes:

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        cv2.rectangle(
            img,
            (x1, y1),
            (x2, y2),
            (0,255,0),
            2
        )

        crop = img[y1:y2, x1:x2]

        cv2.imwrite(
            f"outputs/cropped_plates/plate_{count}.jpg",
            crop
        )

        count += 1

cv2.imwrite(
    "outputs/detected_images/result.jpg",
    img
)

print("Detection Completed")