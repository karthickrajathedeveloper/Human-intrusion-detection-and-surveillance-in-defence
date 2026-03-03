import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from core.detection import run_detection

if __name__ == "__main__":
    print("Starting AI Surveillance System...")
    run_detection(0)