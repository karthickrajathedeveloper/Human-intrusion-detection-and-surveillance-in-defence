import asyncio
import cv2
import io
from datetime import datetime

try:
    from telegram import Bot
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

class AlertSystem:
    def __init__(self, enabled=True, token=None, chat_id=None):
        self.enabled = enabled and TELEGRAM_AVAILABLE
        self.last_alert_time = {}
        self.cooldown = 30   # seconds between same alerts

        bot_token = token or TELEGRAM_BOT_TOKEN
        self.chat_id = chat_id or TELEGRAM_CHAT_ID

        # Skip default values
        if bot_token in ("YOUR_BOT_TOKEN_HERE", "", None) or self.chat_id in ("YOUR_CHAT_ID_HERE", "", None):
            self.enabled = False
            print("[ALERTS] Telegram credentials not configured. Alerts disabled.")
            return

        if self.enabled:
            try:
                self.bot = Bot(token=bot_token)
                print("[ALERTS] Telegram bot initialized ✅")
            except Exception as e:
                print(f"[ALERTS] Telegram failed: {e}")
                self.enabled = False
        else:
            print("[ALERTS] Telegram alerts disabled")

    def send(self, message, frame=None):
        if not self.enabled:
            return
        # Cooldown check
        now = datetime.now().timestamp()
        if message in self.last_alert_time:
            if now - self.last_alert_time[message] < self.cooldown:
                return
        self.last_alert_time[message] = now

        try:
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            loop.run_until_complete(
                self._send_async(message, frame)
            )
        except Exception as e:
            print(f"[ALERTS] Send error: {e}")

    async def _send_async(self, message, frame=None):
        full_msg = f"🛡️ AI SURVEILLANCE ALERT\n{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n{message}"
        await self.bot.send_message(chat_id=self.chat_id, text=full_msg)

        if frame is not None:
            _, buffer = cv2.imencode('.jpg', frame)
            await self.bot.send_photo(
                chat_id=self.chat_id,
                photo=io.BytesIO(buffer.tobytes()),
                caption="📸 Alert snapshot"
            )