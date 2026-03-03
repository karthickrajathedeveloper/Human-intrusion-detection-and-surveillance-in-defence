import cv2
from ultralytics import YOLO
from core.logger import log_event

model = YOLO("yolov8n.pt")


def run_detection(source=0):
    cap = cv2.VideoCapture(source)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame)

        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls = int(box.cls[0])
                label = model.names[cls]

                if label == "person":
                    log_event("Intruder Alert", "Person detected")

        annotated_frame = results[0].plot()
        cv2.imshow("AI Surveillance", annotated_frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()