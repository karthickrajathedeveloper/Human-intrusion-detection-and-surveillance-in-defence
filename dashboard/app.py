import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(
    page_title="AI Surveillance Dashboard",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ AI Defence Surveillance Dashboard")
st.caption("Inspired by AiDef GoI Projects — Real-time threat monitoring")

# --- Metrics ---
log_file = "logs/activity_log.csv"
if os.path.exists(log_file):
    df = pd.read_csv(log_file)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Alerts", len(df))
    col2.metric("Intruder Alerts",   df[df["alert"].str.contains("intruder", case=False)].shape[0])
    col3.metric("Loitering Alerts",  df[df["alert"].str.contains("loitering", case=False)].shape[0])
    col4.metric("Crowd Alerts",      df[df["alert"].str.contains("crowd", case=False)].shape[0])

    st.subheader("📊 Alert Timeline")
    df_count = df.groupby(df["timestamp"].dt.hour).size().reset_index(name="alerts")
    df_count.columns = ["Hour", "Alerts"]
    st.bar_chart(df_count.set_index("Hour"))

    st.subheader("📋 Recent Activity Log")
    st.dataframe(df.sort_values("timestamp", ascending=False).head(50), use_container_width=True)
else:
    st.warning("No logs yet. Run main.py first to start the surveillance system.")
    st.info("Log file expected at: logs/activity_log.csv")

st.sidebar.title("⚙️ System Info")
st.sidebar.info("""
**Modules Active:**
- ✅ Object Detection (YOLOv8)
- ✅ Person Tracking (DeepSORT)
- ✅ Intrusion Detection
- ✅ Behaviour Analysis
- ✅ Telegram Alerts

**Run System:**
```bash
python main.py --source 0
```

**Run Dashboard:**
```bash
streamlit run dashboard/app.py
```
""")