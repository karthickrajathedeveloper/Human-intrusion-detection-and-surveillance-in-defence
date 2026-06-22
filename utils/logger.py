import csv
import os
from datetime import datetime
from config import LOG_FILE

class ActivityLogger:
    def __init__(self):
        os.makedirs("logs", exist_ok=True)
        self.file = open(LOG_FILE, "a", newline="", encoding="utf-8")
        self.writer = csv.writer(self.file)
        if os.path.getsize(LOG_FILE) == 0:
            self.writer.writerow(["timestamp", "alert"])

    def log(self, alert, timestamp=None):
        ts = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.writer.writerow([ts, alert])
        self.file.flush()

    def close(self):
        self.file.close()