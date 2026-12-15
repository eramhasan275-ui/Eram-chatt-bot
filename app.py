import os
import requests
from flask import Flask, request, jsonify

app = Flask(__Flask
requests
gunicorn__)

# Facebook Page Access Token
TOKEN = os.getenv("PAGE_ACCESS_TOKEN")

# Webhook Verify Token
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

# Graph API Version
VERSION = os.getenv("GRAPH_API_VERSION", "vXX.X")

# Welcome Message
WELCOME = """
🎉 আমাদের পেজে আপনাকে স্বাগতম!
❤️ আপনার উপস্থিতিতে আমরা আনন্দিত।
কীভাবে সাহায্য করতে পারি?
"""

# Default Auto Reply
DEFAULT_REPLY = """
আপনার মেসেজের জন্য ধন্যবাদ! ❤️
আমরা শীঘ্রই উত্তর দেব।
"""

# Auto Reply Messages
REPLIES = {
    "hello": "Hello! ❤️ Welcome to our page.",
    "hi": "হ্যালো! 😊 কেমন আছেন?",
    "হাই": "হ্যালো! ❤️",
    "price": "দাম জানতে পণ্যের নাম বলুন।",
    "help": "কী সাহায্য লাগবে বলুন। 😊",
    "ধন্যবাদ": "আপনাকেও ধন্যবাদ! ❤️"
}

# First-time users
users = set()


def send_message(user_id, text):
    if not TOKEN:
        print("PAGE_ACCESS_TOKEN missing!")
        return

    url = f"https://graph.facebook.com/{VERSION}/me/messages"

    payload = {
        "recipient": {"id": user_id},
        "message": {"text": text},
        "messaging_type": "RESPONSE"
    }

    response = requests.post(
        url,
        params={"access_token": TOKEN},
        json=payload,
        timeout=15
    )

    print(response.status_code, response.text)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "ONLINE",
        "bot": "Facebook Auto Reply Bot"
    })


@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200

    return "Verification Failed", 403


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):

            sender = event.get("sender", {}).get("id")
            message = event.get("message", {})

            if not sender or not message.get("text"):
                continue

            if message.get("is_echo"):
                continue

            text = message["text"].lower()

            # First time welcome
            if sender not in users:
                users.add(sender)
                send_message(sender, WELCOME)
                continue

            # Keyword auto reply
            reply = DEFAULT_REPLY

            for keyword, answer in REPLIES.items():
                if keyword in text:
                    reply = answer
                    break

            send_message(sender, reply)

    return "EVENT_RECEIVED", 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000))
    )
