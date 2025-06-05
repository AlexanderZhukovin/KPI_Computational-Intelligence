import os
import xml.etree.ElementTree as ET
from sklearn.model_selection import train_test_split
import shutil


CLASSES = ['forward', 'backward', 'left', 'right']
INPUT_DIR = 'data/train'
OUTPUT_DIR = 'yolo_dataset'


for split in ['train', 'val']:
    os.makedirs(os.path.join(OUTPUT_DIR, 'images', split), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, 'labels', split), exist_ok=True)


def convert_bbox(size, box):
    dw, dh = 1. / size[0], 1. / size[1]
    x = (box[0] + box[2]) / 2.0
    y = (box[1] + box[3]) / 2.0
    w = box[2] - box[0]
    h = box[3] - box[1]
    return x * dw, y * dh, w * dw, h * dh


xml_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.xml')]
image_files = [
    f.replace('.xml', '.jpg')
    for f in xml_files
    if os.path.exists(os.path.join(INPUT_DIR, f.replace('.xml', '.jpg')))
]
train_imgs, val_imgs = train_test_split(image_files, test_size=0.2, random_state=42)


def process_split(image_list, split):
    for img_name in image_list:
        xml_path = os.path.join(INPUT_DIR, img_name.replace('.jpg', '.xml'))
        tree = ET.parse(xml_path)
        root = tree.getroot()

        size = root.find('size')
        w, h = int(size.find('width').text), int(size.find('height').text)

        img_src = os.path.join(INPUT_DIR, img_name)
        img_dst = os.path.join(OUTPUT_DIR, 'images', split, img_name)
        shutil.copyfile(img_src, img_dst)

        label_path = os.path.join(OUTPUT_DIR, 'labels', split, img_name.replace('.jpg', '.txt'))
        with open(label_path, 'w') as f:
            for obj in root.iter('object'):
                cls = obj.find('name').text
                if cls not in CLASSES:
                    continue
                cls_id = CLASSES.index(cls)

                xmlbox = obj.find('bndbox')
                b = [int(xmlbox.find(x).text) for x in ['xmin', 'ymin', 'xmax', 'ymax']]
                bbox = convert_bbox((w, h), b)
                f.write(f"{cls_id} {' '.join(f'{a:.6f}' for a in bbox)}\n")


process_split(train_imgs, 'train')
process_split(val_imgs, 'val')
