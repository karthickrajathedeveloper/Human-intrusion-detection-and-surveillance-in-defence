import sys
import os
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from core.detection import run_detection

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Defence Surveillance System")
    parser.add_argument("--source", default="0", help="Video source (0 for webcam, or path to video file)")
    args = parser.parse_args()

    # Convert to integer if it is a digit (like "0" for webcam)
    source = int(args.source) if args.source.isdigit() else args.source

    print(f"Starting AI Surveillance System on source: {source}...")
    run_detection(source)