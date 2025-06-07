import socket
import time
import cv2
from ultralytics import YOLO

HOST = '127.0.0.1'
PORT = 65432

model = YOLO("D:/Універ/Інтелектуальні обчислення/RGR/yolo_nn/yolov8n/weights/best.pt")
model.to("cuda")
cap = cv2.VideoCapture(0)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print("Waiting for Unity to connect...")
    conn, addr = s.accept()
    print(f"Connected by {addr}")

    with conn:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            results = model.predict(source=frame, show=False, verbose=False)
            result = results[0]

            annotated_frame = result.plot()
            cv2.imshow("YOLO Camera", annotated_frame)

            classes = result.boxes.cls.cpu().numpy()
            if len(classes) > 0:
                command = model.names[int(classes[0])]
            else:
                command = "STAY CALM!!!"

            try:
                print(f"Sending: {command}")
                conn.sendall((command + "\n").encode("utf-8"))
            except BrokenPipeError:
                print("Unity disconnected.")
                break

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            time.sleep(0.1)

cap.release()
cv2.destroyAllWindows()
