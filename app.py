from flask import Flask, request
import requests, os, openai

app = Flask(__name__)

openai.api_key = os.getenv("OPENAI_API_KEY")
whatsapp_token = os.getenv("WHATSAPP_TOKEN")
phone_number_id = os.getenv("PHONE_NUMBER_ID")

VERIFY_TOKEN = "myverifytoken"

@app.route("/webhook", methods=["GET"])
def verify():
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge")
    return "Verification failed", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    if data and "messages" in data["entry"][0]["changes"][0]["value"]:
        message = data["entry"][0]["changes"][0]["value"]["messages"][0]
        user_text = message["text"]["body"]
        from_number = message["from"]

        # Send to ChatGPT
        gpt_response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": user_text}]
        )
        reply = gpt_response.choices[0].message["content"]

        # Send back via WhatsApp
        requests.post(
            f"https://graph.facebook.com/v20.0/{phone_number_id}/messages",
            headers={"Authorization": f"Bearer {whatsapp_token}", "Content-Type": "application/json"},
            json={"messaging_product": "whatsapp", "to": from_number, "text": {"body": reply}}
        )
    return "ok", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
