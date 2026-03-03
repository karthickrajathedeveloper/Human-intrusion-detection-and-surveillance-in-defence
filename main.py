"""
AI Defence Surveillance System
================================
Usage: python main.py --source 0          (webcam)
       python main.py --source video.mp4  (video file)
"""

import cv2
import argparse
import time
from datetime import datetime

from object_detection.detector import ObjectDetector
from intrusion_detection.intruder import IntrusionDetector
from behaviour_analysis.behaviour import BehaviourAnalyzer
from alert_system.alerts import AlertSystem
from utils.logger import ActivityLogger
from utils.drawing import draw_info_panel


def parse_args():
    parser = argparse.ArgumentParser(description="AI Surveillance System")
    parser.add_argument("--source", default=0, help="Video source (0=webcam, path=video file)")
    parser.add_argument("--conf", type=float, default=0.5, help="Confidence threshold")
    parser.add_argument("--save", action="store_true", help="Save output video")
    parser.add_argument("--no-alerts", action="store_true", help="Disable Telegram alerts")
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 60)
    print("  AI DEFENCE SURVEILLANCE SYSTEM  ")
    print("  Inspired by AiDef GoI Projects  ")
    print("=" * 60)
    print(f"\n[INFO] Starting at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"[INFO] Source: {args.source}")

    print("\n[INIT] Loading Object Detector (YOLOv8)...")
    detector = ObjectDetector(conf_threshold=args.conf)

    print("[INIT] Loading Intrusion Detector...")
    intruder = IntrusionDetector()

    print("[INIT] Loading Behaviour Analyzer...")
    behaviour = BehaviourAnalyzer()

    print("[INIT] Loading Alert System...")
    alert = AlertSystem(enabled=not args.no_alerts)

    print("[INIT] Loading Activity Logger...")
    logger = ActivityLogger()

    source = int(args.source) if str(args.source).isdigit() else args.source
    cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        print(f"[ERROR] Cannot open source: {args.source}")
        return

    writer = None
    if args.save:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 20
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(
            f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4",
            fourcc, fps, (w, h)
        )

    print("\n[RUNNING] Press 'q' to quit | 's' to screenshot\n")

    frame_count = 0
    fps_start = time.time()
    current_fps = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[INFO] Stream ended.")
            break

        frame_count += 1

        # MODULE 1: Object Detection
        detections, annotated_frame = detector.detect(frame)

        # MODULE 2: Intrusion Detection
        intruder_alerts = intruder.check(frame, detections)

        # MODULE 3: Behaviour Analysis
        behaviour_alerts = behaviour.analyze(frame, detections)

        # Collect all alerts
        all_alerts = intruder_alerts + behaviour_alerts
        for alert_msg in all_alerts:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            logger.log(alert_msg, timestamp)
            alert.send(alert_msg, annotated_frame)
            print(f"[ALERT] {timestamp} — {alert_msg}")

        # FPS calc
        if frame_count % 30 == 0:
            elapsed = time.time() - fps_start
            current_fps = 30 / elapsed if elapsed > 0 else 0
            fps_start = time.time()

        # Draw UI
        final_frame = draw_info_panel(annotated_frame, detections, all_alerts, current_fps)

        cv2.imshow("AI Surveillance System", final_frame)

        if writer:
            writer.write(final_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            path = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            cv2.imwrite(path, final_frame)
            print(f"[INFO] Screenshot saved: {path}")

    cap.release()
    if writer:
        writer.release()
    cv2.destroyAllWindows()
    logger.close()
    print("\n[INFO] System stopped.")


if __name__ == "__main__":
    main()