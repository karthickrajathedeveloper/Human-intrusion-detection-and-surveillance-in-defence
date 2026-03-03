import cv2
from datetime import datetime

def draw_info_panel(frame, detections, alerts, fps=0):
    h, w = frame.shape[:2]
    overlay = frame.copy()

    # Top bar
    cv2.rectangle(overlay, (0,0), (w, 40), (20,20,20), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

    # Title
    cv2.putText(frame, "AI DEFENCE SURVEILLANCE SYSTEM",
                (10, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    # Timestamp + FPS
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(frame, f"{ts}  |  FPS: {fps:.1f}",
                (w-370, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200,200,200), 1)

    # Person count
    person_count = sum(1 for d in detections if d["label"] == "person")
    cv2.putText(frame, f"Persons: {person_count}",
                (10, h-15), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,255), 2)

    # Active alerts
    for i, alert in enumerate(alerts[-3:]):
        cv2.putText(frame, alert[:60],
                    (10, h-45-(i*25)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0,0,255), 2)

    return frame