import os
import shutil
import xml.etree.ElementTree as ET

IMG_DIR = r"Dataset\raw_dataset\number_plate_images_ocr\number_plate_images_ocr"
XML_DIR = r"Dataset\raw_dataset\number_plate_annos_ocr\number_plate_annos_ocr"

YOLO_IMG_DIR = r"Dataset\images\train"
YOLO_LABEL_DIR = r"Dataset\labels\train"

os.makedirs(YOLO_IMG_DIR, exist_ok=True)
os.makedirs(YOLO_LABEL_DIR, exist_ok=True)

for xml_file in os.listdir(XML_DIR):

    if not xml_file.endswith(".xml"):
        continue

    xml_path = os.path.join(XML_DIR, xml_file)

    tree = ET.parse(xml_path)
    root = tree.getroot()

    filename = root.find("filename").text

    width = float(root.find("size/width").text)
    height = float(root.find("size/height").text)

    obj = root.find("object")

    xmin = float(obj.find("bndbox/xmin").text)
    ymin = float(obj.find("bndbox/ymin").text)
    xmax = float(obj.find("bndbox/xmax").text)
    ymax = float(obj.find("bndbox/ymax").text)

    x_center = ((xmin + xmax) / 2) / width
    y_center = ((ymin + ymax) / 2) / height

    box_width = (xmax - xmin) / width
    box_height = (ymax - ymin) / height

    txt_name = xml_file.replace(".xml", ".txt")

    with open(
        os.path.join(YOLO_LABEL_DIR, txt_name),
        "w"
    ) as f:

        f.write(
            f"0 {x_center} {y_center} {box_width} {box_height}"
        )

    src_img = os.path.join(
        IMG_DIR,
        filename
    )

    if os.path.exists(src_img):

        shutil.copy(
            src_img,
            YOLO_IMG_DIR
        )

print("Conversion Completed Successfully")