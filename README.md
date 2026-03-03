# 🛡️ AI Defence Surveillance System

> Real-time AI-powered surveillance platform inspired by Indian Defence AI projects (AiDef, Government of India)

## Features
- 🎯 Object Detection & Tracking (YOLOv8 + DeepSORT)
- 👤 Intruder Detection (Unknown face recognition)
- 🚶 Behaviour Analysis (Loitering, Crowd, Running)
- 📱 Telegram Alerts with snapshots
- 📊 Streamlit Analytics Dashboard

## Setup
```bash
git clone https://github.com/YOUR_USERNAME/AI-Defence-Surveillance-System
cd AI-Defence-Surveillance-System
pip install -r requirements.txt
```

## Add Known Faces
Put photos named `PersonName.jpg` inside the `known_faces/` folder.

## Run
```bash
# Webcam
python main.py --source 0

# Video file
python main.py --source video.mp4

# Dashboard
streamlit run dashboard/app.py
```

## Project Structure
```
├── object_detection/     YOLOv8 + DeepSORT tracking
├── intrusion_detection/  Face recognition alerts
├── behaviour_analysis/   Loitering, crowd, running detection
├── alert_system/         Telegram bot notifications
├── dashboard/            Streamlit analytics UI
├── utils/                Logging & drawing helpers
└── known_faces/          Add authorised person photos here
```

## Tech Stack
Python | YOLOv8 | OpenCV | DeepSORT | face_recognition | MediaPipe | Streamlit | Telegram Bot API

## Inspired By
AiDef (Artificial Intelligence in Defence) — Government of India initiative for AI in national security.