import face_recognition
import cv2
import os
import numpy as np
from config import KNOWN_FACES_DIR

class IntrusionDetector:
    def __init__(self):
        self.known_encodings = []
        self.known_names     = []
        self._load_known_faces()

    def _load_known_faces(self):
        if not os.path.exists(KNOWN_FACES_DIR):
            os.makedirs(KNOWN_FACES_DIR)
            return
        for filename in os.listdir(KNOWN_FACES_DIR):
            if filename.lower().endswith((".jpg",".jpeg",".png")):
                path  = os.path.join(KNOWN_FACES_DIR, filename)
                image = face_recognition.load_image_file(path)
                encs  = face_recognition.face_encodings(image)
                if encs:
                    self.known_encodings.append(encs[0])
                    self.known_names.append(os.path.splitext(filename)[0])
        print(f"[INTRUDER] Loaded {len(self.known_names)} known faces: {self.known_names}")

    def check(self, frame, detections):
        alerts = []
        persons = [d for d in detections if d["label"] == "person"]
        if not persons:
            return alerts

        small  = cv2.resize(frame, (0,0), fx=0.5, fy=0.5)
        rgb    = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        locs   = face_recognition.face_locations(rgb)
        encs   = face_recognition.face_encodings(rgb, locs)

        for enc, loc in zip(encs, locs):
            if self.known_encodings:
                matches   = face_recognition.compare_faces(self.known_encodings, enc, tolerance=0.55)
                distances = face_recognition.face_distance(self.known_encodings, enc)
                best      = np.argmin(distances)
                name      = self.known_names[best] if matches[best] else "UNKNOWN INTRUDER"
            else:
                name = "UNKNOWN INTRUDER"

            if name == "UNKNOWN INTRUDER":
                alerts.append(f"🚨 Unknown intruder detected!")

            # Draw on frame
            top,right,bottom,left = [v*2 for v in loc]
            color = (0,255,0) if name != "UNKNOWN INTRUDER" else (0,0,255)
            cv2.rectangle(frame, (left,top), (right,bottom), color, 2)
            cv2.putText(frame, name, (left, top-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        return alerts