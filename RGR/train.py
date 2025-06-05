if __name__ == '__main__':
    from ultralytics import YOLO

    model = YOLO("yolov8n.pt")
    model.train(
        data="data.yaml",
        epochs=50,
        imgsz=720,
        batch=4,
        augment=True,
        degrees=10,
        scale=0.5,
        shear=2.0,
        flipud=0.1,
        fliplr=0.5
    )
