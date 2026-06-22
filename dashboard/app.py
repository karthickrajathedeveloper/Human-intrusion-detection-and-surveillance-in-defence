import streamlit as st
import pandas as pd
import os
import time
import cv2
import io
from datetime import datetime
import sys

# Add parent directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import core modules
from object_detection.detector import ObjectDetector
from behaviour_analysis.behaviour import BehaviourAnalyzer
from alert_system.alerts import AlertSystem
from utils.drawing import draw_info_panel
from utils.logger import ActivityLogger

# Try face recognition
try:
    from intrusion_detection.intruder import IntrusionDetector
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False

# Page Configuration
st.set_page_config(
    page_title="AI Surveillance Command Center",
    page_icon="🛡️",
    layout="wide"
)

# Custom premium styling
st.markdown("""
<style>
    .metric-card {
        background-color: #1e222b;
        border-radius: 8px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        border-left: 5px solid #00ff00;
        margin-bottom: 10px;
    }
    .alert-card-danger {
        background-color: rgba(255, 75, 75, 0.15);
        border: 1px solid rgba(255, 75, 75, 0.4);
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
        border-left: 5px solid #ff4b4b;
    }
    .alert-card-warning {
        background-color: rgba(255, 165, 0, 0.15);
        border: 1px solid rgba(255, 165, 0, 0.4);
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
        border-left: 5px solid #ffa500;
    }
</style>
""", unsafe_allow_html=True)

# Main Title Header
st.title("🛡️ AI Defence Surveillance Command Center")
st.caption("Inspired by AiDef GoI Projects — Real-time threat detection and tracking dashboard")

if "running" not in st.session_state:
    st.session_state.running = False
if "last_recording" not in st.session_state:
    st.session_state.last_recording = None
if "last_source_type" not in st.session_state:
    st.session_state.last_source_type = "💻 Local Webcam"

# Cache detector & analyzer to avoid reloading on every frame/rerun
@st.cache_resource
def get_detector(conf_threshold, classes_tuple):
    det = ObjectDetector(conf_threshold=conf_threshold)
    det.target_classes = list(classes_tuple)
    return det

@st.cache_resource
def get_behaviour():
    return BehaviourAnalyzer()

@st.cache_resource
def get_intruder(enabled):
    if enabled and FACE_RECOGNITION_AVAILABLE:
        return IntrusionDetector()
    return None

# --- SIDEBAR CONTROLS ---
st.sidebar.title("⚙️ Control Panel")

# Section 1: Telegram Bot Credentials
st.sidebar.subheader("📱 Telegram Alert System")
enable_alerts = st.sidebar.checkbox("Enable Telegram Alerts", value=False)
bot_token = st.sidebar.text_input("Bot Token", type="password", placeholder="Enter bot token...")
chat_id = st.sidebar.text_input("Chat ID", placeholder="Enter chat ID...")

if st.sidebar.button("⚡ Test Bot Connection"):
    if bot_token and chat_id:
        test_alert = AlertSystem(enabled=True, token=bot_token, chat_id=chat_id)
        if test_alert.enabled:
            test_alert.send("Test message from your AI Surveillance Command Center! Connection is working. ✅")
            st.sidebar.success("Test alert sent! Please check your Telegram chat.")
        else:
            st.sidebar.error("Failed to connect. Make sure your bot is active and credentials are correct.")
    else:
        st.sidebar.error("Please enter both Bot Token and Chat ID.")

st.sidebar.markdown("---")

# Section 2: Detection Settings
st.sidebar.subheader("🎯 Detection Settings")
conf_threshold = st.sidebar.slider("Confidence Threshold", 0.1, 1.0, 0.5, 0.05)

# Target classes (default classes to track)
selected_classes = ["person", "car", "motorcycle", "backpack", "knife"]

# Face Recognition checkbox with dependency check
if FACE_RECOGNITION_AVAILABLE:
    enable_face_rec = st.sidebar.checkbox("Enable Face Recognition", value=False, help="Match detected faces with photos in known_faces/")
else:
    enable_face_rec = False
    st.sidebar.checkbox("Enable Face Recognition", value=False, disabled=True, help="Disabled: face_recognition library not installed.")
    st.sidebar.warning("⚠️ Install cmake/face-recognition to enable Face ID.")

st.sidebar.markdown("---")

# Section 3: Interface Display Settings
st.sidebar.subheader("📺 Display Settings")
layout_mode = st.sidebar.selectbox(
    "Display Layout", 
    ["Split View (Standard)", "Theater Mode (Maximize Camera)"], 
    index=0
)

st.sidebar.markdown("---")

# --- MAIN TABBED INTERFACE ---
tab1, tab2 = st.tabs(["🎥 Live Surveillance", "📊 Historical Analytics"])

# ================= TAB 1: LIVE SURVEILLANCE =================
with tab1:
    st.subheader("Surveillance Control Panel")
    
    # 1. Source Choice
    source_type = st.radio("Select Input Video Source:", ["💻 Local Webcam", "📁 Upload Video File"], horizontal=True, disabled=st.session_state.running)
    
    # State tracking and clear mechanism when switching between Webcam and File Upload
    if st.session_state.last_source_type != source_type:
        st.session_state.last_source_type = source_type
        st.session_state.last_recording = None
        if "rec_path" in st.session_state:
            del st.session_state.rec_path
        if "cap" in st.session_state and st.session_state.cap:
            st.session_state.cap.release()
            del st.session_state.cap
        if "writer" in st.session_state and st.session_state.writer:
            st.session_state.writer.release()
            del st.session_state.writer
        st.rerun()
        
    video_source = 0
    file_uploaded = False
    
    if source_type == "📁 Upload Video File":
        # Dynamic key based on last_source_type triggers clean state reset on change
        uploaded_file = st.file_uploader(
            "Upload Video (mp4, avi, mov)", 
            type=["mp4", "avi", "mov"], 
            disabled=st.session_state.running,
            key=f"uploader_{st.session_state.last_source_type}"
        )
        if uploaded_file is not None:
            temp_dir = "temp"
            os.makedirs(temp_dir, exist_ok=True)
            video_source = os.path.join(temp_dir, uploaded_file.name)
            if not st.session_state.running:
                with open(video_source, "wb") as f:
                    f.write(uploaded_file.getbuffer())
            file_uploaded = True
            st.success(f"Video ready: `{uploaded_file.name}`")
            if not st.session_state.running:
                st.write("#### 🎥 Play Original Uploaded Video")
                st.video(video_source)
        else:
            st.info("Please upload a video file to proceed.")
    else:
        video_source = 0
        st.success("Webcam selected as video source.")

    st.markdown("---")

    # Set layout dynamically based on display settings (Split vs Theater Mode)
    if layout_mode == "Theater Mode (Maximize Camera)":
        video_placeholder = st.empty()
        status_placeholder = st.empty()
        st.write("#### 🚨 Real-time Alerts")
        alerts_placeholder = st.empty()
    else:
        col_video, col_alerts = st.columns([2, 1])
        with col_video:
            video_placeholder = st.empty()
            status_placeholder = st.empty()
        with col_alerts:
            st.write("#### 🚨 Real-time Alerts")
            alerts_placeholder = st.empty()

    # Dynamic Control Buttons based on Source Type
    if source_type == "💻 Local Webcam":
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            start_clicked = st.button("▶️ Start Webcam Surveillance", disabled=st.session_state.running, use_container_width=True)
        with col_btn2:
            if st.session_state.running:
                stop_clicked = st.button("⏹️ Stop Webcam Surveillance", disabled=False, use_container_width=True)
            elif st.session_state.get("last_recording") and os.path.exists(st.session_state.last_recording):
                with open(st.session_state.last_recording, "rb") as file:
                    video_bytes = file.read()
                st.download_button(
                    label="📥 Download Processed Video",
                    data=video_bytes,
                    file_name="processed_surveillance.mp4",
                    mime="video/mp4",
                    use_container_width=True
                )
                stop_clicked = False
            else:
                stop_clicked = st.button("⏹️ Stop Webcam Surveillance", disabled=True, use_container_width=True)
            
        if start_clicked:
            cap = cv2.VideoCapture(video_source)
            if not cap.isOpened():
                st.error("Error: Could not open webcam.")
            else:
                # Warm-up loop for webcam
                warmed_up = False
                frame = None
                for _ in range(15):
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        warmed_up = True
                        break
                    time.sleep(0.1)
                    
                if not warmed_up or frame is None:
                    st.error("Could not capture any frames from webcam. Please check connection.")
                    cap.release()
                else:
                    st.session_state.running = True
                    st.session_state.cap = cap
                    st.session_state.frame_count = 0
                    st.session_state.active_alerts = []
                    st.session_state.fps_start = time.time()
                    st.session_state.current_fps = 0
                    
                    # Video Writer setup for output recording using avc1
                    os.makedirs("recordings", exist_ok=True)
                    rec_path = f"recordings/recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
                    st.session_state.rec_path = rec_path
                    
                    height, width = frame.shape[:2]
                    fps = 20
                    
                    try:
                        fourcc = cv2.VideoWriter_fourcc(*'avc1')
                        st.session_state.writer = cv2.VideoWriter(rec_path, cv2.CAP_MSMF, fourcc, fps, (width, height))
                        if not st.session_state.writer.isOpened():
                            st.session_state.writer = cv2.VideoWriter(rec_path, fourcc, fps, (width, height))
                        if not st.session_state.writer.isOpened():
                            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                            st.session_state.writer = cv2.VideoWriter(rec_path, fourcc, fps, (width, height))
                    except Exception:
                        try:
                            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                            st.session_state.writer = cv2.VideoWriter(rec_path, fourcc, fps, (width, height))
                        except Exception:
                            st.session_state.writer = None
                    
                    st.session_state.alert_system = AlertSystem(enabled=enable_alerts, token=bot_token, chat_id=chat_id)
                    st.rerun()

        if stop_clicked:
            st.session_state.running = False
            if "cap" in st.session_state and st.session_state.cap:
                st.session_state.cap.release()
            if "writer" in st.session_state and st.session_state.writer:
                st.session_state.writer.release()
            st.session_state.last_recording = st.session_state.rec_path
            st.rerun()
            
    else:
        # Video File Upload Source
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            play_clicked = st.button("▶️ Play Surveillance", disabled=st.session_state.running, use_container_width=True)
        with col_btn2:
            # Enable download if recording is ready, else show disabled placeholder button
            if st.session_state.get("last_recording") and os.path.exists(st.session_state.last_recording):
                with open(st.session_state.last_recording, "rb") as file:
                    video_bytes = file.read()
                st.download_button(
                    label="📥 Download Processed Video",
                    data=video_bytes,
                    file_name="processed_surveillance.mp4",
                    mime="video/mp4",
                    use_container_width=True
                )
            else:
                st.button("📥 Download Processed Video", disabled=True, use_container_width=True)
                
        if play_clicked:
            if source_type == "📁 Upload Video File" and not file_uploaded:
                st.error("Please upload a video file first.")
            else:
                cap = cv2.VideoCapture(video_source)
                if not cap.isOpened():
                    st.error("Error: Could not open video file.")
                else:
                    # Warm-up loop
                    warmed_up = False
                    frame = None
                    for _ in range(15):
                        ret, frame = cap.read()
                        if ret and frame is not None:
                            warmed_up = True
                            break
                        time.sleep(0.1)
                        
                    if not warmed_up or frame is None:
                        st.error("Could not capture frames from video file.")
                        cap.release()
                    else:
                        st.session_state.running = True
                        st.session_state.cap = cap
                        st.session_state.frame_count = 0
                        st.session_state.active_alerts = []
                        st.session_state.fps_start = time.time()
                        st.session_state.current_fps = 0
                        
                        os.makedirs("recordings", exist_ok=True)
                        rec_path = f"recordings/recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
                        st.session_state.rec_path = rec_path
                        
                        height, width = frame.shape[:2]
                        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 20
                        if fps <= 0 or fps > 60:
                            fps = 20
                            
                        try:
                            fourcc = cv2.VideoWriter_fourcc(*'avc1')
                            st.session_state.writer = cv2.VideoWriter(rec_path, cv2.CAP_MSMF, fourcc, fps, (width, height))
                            if not st.session_state.writer.isOpened():
                                st.session_state.writer = cv2.VideoWriter(rec_path, fourcc, fps, (width, height))
                            if not st.session_state.writer.isOpened():
                                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                                st.session_state.writer = cv2.VideoWriter(rec_path, fourcc, fps, (width, height))
                        except Exception:
                            try:
                                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                                st.session_state.writer = cv2.VideoWriter(rec_path, fourcc, fps, (width, height))
                            except Exception:
                                st.session_state.writer = None
                        
                        st.session_state.alert_system = AlertSystem(enabled=enable_alerts, token=bot_token, chat_id=chat_id)
                        st.rerun()

    # --- EXECUTION PIPELINE ROUTING ---
    if st.session_state.running:
        if "cap" not in st.session_state or st.session_state.cap is None:
            st.session_state.running = False
            st.rerun()
            
        detector = get_detector(conf_threshold, tuple(selected_classes))
        behaviour = get_behaviour()
        intruder = get_intruder(enable_face_rec)
        alert_system = st.session_state.get("alert_system") or AlertSystem(enabled=enable_alerts, token=bot_token, chat_id=chat_id)
        
        cap = st.session_state.cap
        writer = st.session_state.get("writer")

        if source_type == "💻 Local Webcam":
            try:
                # Synchronous loop for Webcam to avoid screen flickering and prevent MSMF buffer overruns
                while st.session_state.running:
                    ret, frame = cap.read()
                    if not ret:
                        st.session_state.running = False
                        st.warning("Webcam stream interrupted or no frames received.")
                        break
                    
                    st.session_state.frame_count += 1
                    detections, annotated_frame = detector.detect(frame)
                    
                    intruder_alerts = []
                    if intruder is not None:
                        intruder_alerts = intruder.check(frame, detections)
                    behaviour_alerts = behaviour.analyze(frame, detections)
                    current_alerts = intruder_alerts + behaviour_alerts
                    
                    logger = ActivityLogger()
                    for msg in current_alerts:
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        logger.log(msg, timestamp)
                        alert_system.send(msg, annotated_frame)
                        if msg not in st.session_state.active_alerts:
                            st.session_state.active_alerts.insert(0, msg)
                            st.session_state.active_alerts = st.session_state.active_alerts[:10]
                    logger.close()

                    if st.session_state.frame_count % 15 == 0:
                        elapsed = time.time() - st.session_state.fps_start
                        st.session_state.current_fps = 15 / elapsed if elapsed > 0 else 0
                        st.session_state.fps_start = time.time()

                    final_frame = draw_info_panel(annotated_frame, detections, current_alerts, st.session_state.current_fps)
                    if writer is not None:
                        writer.write(final_frame)

                    final_rgb = cv2.cvtColor(final_frame, cv2.COLOR_BGR2RGB)
                    video_placeholder.image(final_rgb, channels="RGB", width=550)

                    status_placeholder.markdown(
                        f"🤖 **Status**: Running Webcam... | ⚡ **FPS**: `{st.session_state.current_fps:.1f}` | 📁 **Frames**: `{st.session_state.frame_count}`"
                    )

                    alert_html = ""
                    for a in st.session_state.active_alerts:
                        css_class = "alert-card-danger" if "intruder" in a.lower() or "panic" in a.lower() or "running" in a.lower() else "alert-card-warning"
                        alert_html += f'<div class="{css_class}"><b>{datetime.now().strftime("%H:%M:%S")}</b><br>{a}</div>'
                    if alert_html == "":
                        alert_html = "<p>No active threats detected.</p>"
                    alerts_placeholder.markdown(alert_html, unsafe_allow_html=True)
                    
                    time.sleep(0.01)
            finally:
                # Cleanup resources if loop finishes or is aborted by user Rerun
                if not st.session_state.running:
                    cap.release()
                    if writer is not None:
                        writer.release()
                    st.session_state.last_recording = st.session_state.rec_path
                    st.rerun()
            
        else:
            # 2. Uploaded Video synchronous loop (Full speed processing)
            try:
                # Create a progress bar in main view
                progress_bar = st.progress(0)
                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 100
                
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    st.session_state.frame_count += 1
                    detections, annotated_frame = detector.detect(frame)
                    
                    intruder_alerts = []
                    if intruder is not None:
                        intruder_alerts = intruder.check(frame, detections)
                    behaviour_alerts = behaviour.analyze(frame, detections)
                    current_alerts = intruder_alerts + behaviour_alerts
                    
                    logger = ActivityLogger()
                    for msg in current_alerts:
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        logger.log(msg, timestamp)
                        alert_system.send(msg, annotated_frame)
                        if msg not in st.session_state.active_alerts:
                            st.session_state.active_alerts.insert(0, msg)
                            st.session_state.active_alerts = st.session_state.active_alerts[:10]
                    logger.close()

                    if st.session_state.frame_count % 15 == 0:
                        elapsed = time.time() - st.session_state.fps_start
                        st.session_state.current_fps = 15 / elapsed if elapsed > 0 else 0
                        st.session_state.fps_start = time.time()

                    final_frame = draw_info_panel(annotated_frame, detections, current_alerts, st.session_state.current_fps)
                    writer.write(final_frame)

                    # Update video preview placeholder
                    final_rgb = cv2.cvtColor(final_frame, cv2.COLOR_BGR2RGB)
                    video_placeholder.image(final_rgb, channels="RGB", width=550)

                    # Progress bar
                    progress_pct = min(1.0, float(st.session_state.frame_count) / float(total_frames))
                    progress_bar.progress(progress_pct)

                    status_placeholder.markdown(
                        f"🤖 **Status**: Processing Video file... | ⚡ **FPS**: `{st.session_state.current_fps:.1f}` | 📁 **Frames**: `{st.session_state.frame_count}/{total_frames}`"
                    )

                    alert_html = ""
                    for a in st.session_state.active_alerts:
                        css_class = "alert-card-danger" if "intruder" in a.lower() or "panic" in a.lower() or "running" in a.lower() else "alert-card-warning"
                        alert_html += f'<div class="{css_class}"><b>{datetime.now().strftime("%H:%M:%S")}</b><br>{a}</div>'
                    if alert_html == "":
                        alert_html = "<p>No active threats detected.</p>"
                    alerts_placeholder.markdown(alert_html, unsafe_allow_html=True)
                    
                    time.sleep(0.005)
            finally:
                st.session_state.running = False
                cap.release()
                writer.release()
                st.session_state.last_recording = st.session_state.rec_path
                st.success("Surveillance stream finished.")
                st.rerun()

    # Playback options for the last recorded session (centered in compact 2/3 column layout)
    if not st.session_state.running and st.session_state.last_recording and os.path.exists(st.session_state.last_recording):
        st.markdown("### 🎥 Play Processed Video")
        st.info("Surveillance recording has been saved successfully. You can play the fully recognized video below:")
        
        # Constrain playback width using a smaller sub-column (ratio 1.5:2.5) to reduce play screen size
        col_play_screen, _ = st.columns([1.5, 2.5])
        with col_play_screen:
            st.video(st.session_state.last_recording)

# ================= TAB 2: HISTORICAL ANALYTICS =================
with tab2:
    st.subheader("Historical Analytics Dashboard")
    
    log_file = "logs/activity_log.csv"
    if os.path.exists(log_file):
        try:
            df = pd.read_csv(log_file)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            
            # --- Metrics ---
            col1, col2, col3, col4 = st.columns(4)
            
            total_alerts = len(df)
            intruder_alerts = df[df["alert"].str.contains("intruder", case=False, na=False)].shape[0]
            loiter_alerts = df[df["alert"].str.contains("loitering", case=False, na=False)].shape[0]
            crowd_alerts = df[df["alert"].str.contains("crowd", case=False, na=False)].shape[0]
            
            with col1:
                st.markdown(f'<div class="metric-card"><h3>Total Alerts</h3><h2>🚨 {total_alerts}</h2></div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="metric-card"><h3>Intruders</h3><h2>👤 {intruder_alerts}</h2></div>', unsafe_allow_html=True)
            with col3:
                st.markdown(f'<div class="metric-card"><h3>Loitering</h3><h2>🚶 {loiter_alerts}</h2></div>', unsafe_allow_html=True)
            with col4:
                st.markdown(f'<div class="metric-card"><h3>Crowds</h3><h2>👥 {crowd_alerts}</h2></div>', unsafe_allow_html=True)

            st.write("---")

            # --- Chart ---
            st.subheader("📊 Alert Timeline (Distribution by Hour)")
            if not df.empty:
                df_count = df.groupby(df["timestamp"].dt.hour).size().reset_index(name="alerts")
                df_count.columns = ["Hour of Day", "Alert Count"]
                st.bar_chart(df_count.set_index("Hour of Day"))
            else:
                st.info("No timeline data to display.")

            st.write("---")

            # --- Data Log Table ---
            st.subheader("📋 Detailed Event Logs (Recent 100 Logs)")
            st.dataframe(
                df.sort_values("timestamp", ascending=False).head(100),
                use_container_width=True
            )
            
            # Delete option
            if st.button("🗑️ Clear Activity Logs"):
                with open(log_file, "w", newline="") as f:
                    import csv
                    writer = csv.writer(f)
                    writer.writerow(["timestamp", "alert"])
                st.success("Activity logs cleared successfully. Refresh the page.")
                st.rerun()
                
        except Exception as e:
            st.error(f"Error loading logs: {e}")
    else:
        st.warning("No logs found yet. Start the surveillance stream in Tab 1 to generate activity logs.")
        st.info(f"Log file path expected at: `{log_file}`")