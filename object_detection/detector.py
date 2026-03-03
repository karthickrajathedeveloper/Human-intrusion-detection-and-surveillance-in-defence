from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort
import cv2
from config import CONFIDENCE_THRESHOLD, CLASSES_TO_DETECT

class ObjectDetector:
    def __init__(self, conf_threshold=CONFIDENCE_THRESHOLD):
        self.model = YOLO("yolov8n.pt")   # auto-downloads on first run
        self.tracker = DeepSort(max_age=30)
        self.conf = conf_threshold
        self.target_classes = CLASSES_TO_DETECT

    def detect(self, frame):
        results = self.model(frame, conf=self.conf, verbose=False)[0]
        detections = []
        raw_dets = []

        for box in results.boxes:
            cls_id  = int(box.cls[0])
            label   = self.model.names[cls_id]
            conf    = float(box.conf[0])
            x1,y1,x2,y2 = map(int, box.xyxy[0])

            if label in self.target_classes:
                detections.append({
                    "label": label,
                    "conf":  conf,
                    "bbox":  (x1, y1, x2, y2)
                })
                raw_dets.append(([x1, y1, x2-x1, y2-y1], conf, label))

        # Update tracker
        tracks = self.tracker.update_tracks(raw_dets, frame=frame)
        for track in tracks:
            if not track.is_confirmed():
                continue
            for det in detections:
                x1,y1,x2,y2 = det["bbox"]
                tx1,ty1,tx2,ty2 = map(int, track.to_ltrb())
                if abs(x1-tx1) < 20 and abs(y1-ty1) < 20:
                    det["track_id"] = track.track_id

        # Draw boxes
        annotated = frame.copy()
        for det in detections:
            x1,y1,x2,y2 = det["bbox"]
            tid  = det.get("track_id", "?")
            color = (0, 255, 0) if det["label"] == "person" else (255, 165, 0)
            cv2.rectangle(annotated, (x1,y1), (x2,y2), color, 2)
            cv2.putText(annotated, f"{det['label']} #{tid} {det['conf']:.2f}",
                        (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        return detections, annotated