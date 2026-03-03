# ============================================
#   CONFIGURATION — Edit before running
# ============================================

# Telegram Bot (get from @BotFather on Telegram)
TELEGRAM_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
TELEGRAM_CHAT_ID   = "YOUR_CHAT_ID_HERE"

# Detection Settings
CONFIDENCE_THRESHOLD = 0.5
CLASSES_TO_DETECT = ["person", "car", "motorcycle", "backpack", "knife"]

# Behaviour Settings
LOITER_SECONDS     = 10   # seconds before loitering alert
CROWD_THRESHOLD    = 5    # people count before crowd alert

# Paths
KNOWN_FACES_DIR    = "known_faces/"
LOG_FILE           = "logs/activity_log.csv"