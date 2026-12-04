bot.py
while True:
        try:
            params = {"timeout": 25}
            if offset is not None:
                params["offset"] = offset

            response = requests.get(
                API + "/getUpdates",
                params=params,
                timeout=35
            )
            updates = response.json().get("result", [])

            for update in updates:
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat = msg.get("chat", {})
                chat_id = chat.get("id")
                command = msg.get("text", "")

                if not chat_id:
                    continue

                if command.startswith("/start"):
                    subscribers.add(chat_id)
                    send_message(
                        chat_id,
                        "SHO-AI-SIGNAL-PRO ga xush kelibsiz!\n"
                        "Bot faol.\n"
                        "Bozor signallari 5 daqiqalik."
                    )

                elif command.startswith("/help"):
                    send_message(
                        chat_id,
                        "/start - Botni ishga tushirish\n"
                        "/help - Yordam"
                    )

        except Exception as e:
            print("Telegram polling error:", e)
            time.sleep(5)

if name == "main":
    threading.Thread(
        target=market_worker,
        daemon=True
    ).start()

    threading.Thread(
        target=telegram_worker,
        daemon=True
    ).start()

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
