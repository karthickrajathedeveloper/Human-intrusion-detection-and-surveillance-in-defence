import time
from collections import defaultdict
from config import LOITER_SECONDS, CROWD_THRESHOLD

class BehaviourAnalyzer:
    def __init__(self):
        self.track_history  = defaultdict(list)   # track_id -> list of (x,y,time)
        self.loiter_alerted = set()

    def analyze(self, frame, detections):
        alerts  = []
        persons = [d for d in detections if d["label"] == "person"]

        # --- CROWD DETECTION ---
        if len(persons) >= CROWD_THRESHOLD:
            alerts.append(f"🚨 Crowd detected! {len(persons)} people in frame.")

        for det in persons:
            tid = det.get("track_id")
            if tid is None:
                continue

            x1,y1,x2,y2 = det["bbox"]
            cx = (x1+x2)//2
            cy = (y1+y2)//2
            now = time.time()

            self.track_history[tid].append((cx, cy, now))
            # Keep only last 60 seconds of history
            self.track_history[tid] = [(x,y,t) for x,y,t in self.track_history[tid]
                                       if now-t < 60]

            history = self.track_history[tid]

            # --- LOITERING DETECTION ---
            if len(history) > 2:
                duration = history[-1][2] - history[0][2]
                xs = [p[0] for p in history]
                ys = [p[1] for p in history]
                movement = ((max(xs)-min(xs))**2 + (max(ys)-min(ys))**2)**0.5

                if duration >= LOITER_SECONDS and movement < 80:
                    if tid not in self.loiter_alerted:
                        alerts.append(f"⚠️ Loitering detected! Person #{tid} stationary for {int(duration)}s")
                        self.loiter_alerted.add(tid)
                elif movement > 150:
                    self.loiter_alerted.discard(tid)

            # --- RUNNING / PANIC DETECTION ---
            if len(history) >= 5:
                recent = history[-5:]
                speeds = []
                for i in range(1, len(recent)):
                    dx = recent[i][0]-recent[i-1][0]
                    dy = recent[i][1]-recent[i-1][1]
                    dt = recent[i][2]-recent[i-1][2] or 0.001
                    speeds.append(((dx**2+dy**2)**0.5)/dt)
                avg_speed = sum(speeds)/len(speeds)
                if avg_speed > 200:
                    alerts.append(f"🚨 Fast movement detected! Person #{tid} may be running.")

        return alerts