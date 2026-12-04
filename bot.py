
import os
import hmac
import logging
import requests

from html import escape
from flask import Flask, request, jsonify

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

TELEGRAM_API = "https://api.telegram.org"


def send_telegram(message, chat_id=None):
    target_chat_id = chat_id or CHAT_ID

    if not BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN sozlanmagan")

    if not target_chat_id:
        raise RuntimeError("TELEGRAM_CHAT_ID sozlanmagan")

    url = f"{TELEGRAM_API}/bot{BOT_TOKEN}/sendMessage"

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

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError("Telegram xabarni qabul qilmadi")

    return result


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "bot": "SHO AI SIGNAL PRO"
    }), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/webhook", methods=["POST"])
def webhook():
    if not WEBHOOK_SECRET:
        return jsonify({"error": "Webhook sozlanmagan"}), 500

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    received_secret = str(data.get("secret", ""))

    if not hmac.compare_digest(
        received_secret,
        WEBHOOK_SECRET
    ):
        return jsonify({"error": "Unauthorized"}), 401

    action = str(data.get("action", "")).upper()

    if action not in ("BUY", "SELL"):
        return jsonify({"error": "Invalid signal"}), 400

    symbol = escape(str(data.get("symbol", "OTC")))
    timeframe = escape(str(data.get("timeframe", "5m")))
    entry = escape(str(data.get("entry", "N/A")))
    stop_loss = escape(str(data.get("sl", "N/A")))
    take_profit = escape(str(data.get("tp", "N/A")))
    strength = escape(str(data.get("strength", "N/A")))

    message = (
        "🚨 <b>SHO AI SIGNAL PRO</b>\n\n"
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

    except requests.RequestException:
        app.logger.exception("Telegram API ulanish xatosi")
        return jsonify({
            "error": "Telegram API bilan aloqa xatosi"
        }), 502

    except Exception:
        app.logger.exception("Signal yuborish xatosi")
        return jsonify({
            "error": "Signal yuborilmadi"
        }), 500


@app.route("/telegram", methods=["POST"])
def telegram_webhook():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    message = data.get("message", {})

    if not isinstance(message, dict):
        return jsonify({"ok": True}), 200

    text = str(message.get("text", "")).strip()
    chat = message.get("chat", {})
    chat_id = chat.get("id") if isinstance(chat, dict) else None

    if not chat_id:
        return jsonify({"ok": True}), 200

    try:
        if text == "/start":
            send_telegram(
                "Assalomu alaykum!\n"
                "SHO AI SIGNAL PRO botiga xush kelibsiz!\n\n"
                "Bot faol ishlamoqda.\n"
                "Timeframe: 5 daqiqa.\n\n"
                "Buyruqlar:\n"
                "/start - Boshlash\n"
                "/status - Bot holati\n"
                "/help - Yordam",
                chat_id
            )

        elif text == "/help":
            send_telegram(
                "SHO AI SIGNAL PRO yordam bo'limi.\n"
                "/start - Boshlash\n"
                "/status - Bot holati",
                chat_id
            )

        elif text == "/status":
            send_telegram(
                "SHO AI SIGNAL PRO faol!\n"
                "Timeframe: 5 daqiqa.\n"
                "Signal tizimi: sozlanmoqda.",
                chat_id
            )

    except Exception:
        app.logger.exception("Telegram webhook xatosi")
        return jsonify({"error": "Message delivery failed"}), 502

    return jsonify({"ok": True}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
