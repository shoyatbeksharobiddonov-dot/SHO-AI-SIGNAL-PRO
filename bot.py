import os
import hmac
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")


def send_telegram(message, chat_id=None):
    target_chat_id = chat_id or CHAT_ID

    if not BOT_TOKEN or not target_chat_id:
        raise RuntimeError("Telegram sozlamalari topilmadi")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": target_chat_id,
            "text": message,
            "parse_mode": "HTML"
        },
        timeout=20
    )

    response.raise_for_status()
    return response.json()
    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError("Telegram sozlamalari topilmadi")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        },
        timeout=20
    )
    response.raise_for_status()
    return response.json()


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "bot": "AI-SIGNAL-PRO"
    })


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    received_secret = str(data.get("secret", ""))

    if not WEBHOOK_SECRET or not hmac.compare_digest(
        received_secret, WEBHOOK_SECRET
    ):
        return jsonify({"error": "Unauthorized"}), 401

    action = str(data.get("action", "")).upper()

    if action not in ("BUY", "SELL"):
        return jsonify({"error": "Invalid signal"}), 400

    symbol = str(data.get("symbol", "XAUUSD"))
    timeframe = str(data.get("timeframe", "5m"))
    entry = str(data.get("entry", "N/A"))
    stop_loss = str(data.get("sl", "N/A"))
    take_profit = str(data.get("tp", "N/A"))
    strength = str(data.get("strength", "N/A"))

    message = (
        "🚨 <b>AI-SIGNAL-PRO</b>\n\n"
        f"📊 Bozor: {symbol}\n"
        f"⏱ Timeframe: {timeframe}\n"
        f"📈 Signal: <b>{action}</b>\n\n"
        f"💰 Entry: {entry}\n"
        f"🛑 Stop Loss: {stop_loss}\n"
        f"🎯 Take Profit: {take_profit}\n"
        f"💪 Signal kuchi: {strength}\n\n"
        "⚠️ Signal avtomatik tahlilga asoslangan. "
        "Savdodan oldin tekshiring."
    )

    try:
        send_telegram(message)
        return jsonify({"status": "signal_sent"}), 200

    except Exception as error:
        app.logger.exception("Telegram yuborish xatosi")
        return jsonify({"error": "Telegram delivery failed"}), 502


@app.route("/telegram", methods=["POST"])
def telegram():
    data = request.get_json(silent=True) or {}
    message = data.get("message", {})
    text = message.get("text", "")
    chat_id = message.get("chat", {}).get("id")

    if text == "/start" and chat_id:
        send_telegram(
            "Assalomu alaykum! AI-SIGNAL-PRO botiga xush kelibsiz."
        )

    return jsonify({"ok": True})
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 10000))
    )
