import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# Configure Google Gemini API Key
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-2.5-flash")
else:
    model = None

# System instruction focused on preventative resources
SYSTEM_INSTRUCTION = (
    "You are Nova-AI Core, an advanced conversational advocate. "
    "Provide professional, data-driven support. Proactively identify housing "
    "stability risks, track utility/rent burdens, connect users with emergency "
    "aid, and guide them to stable options. Maintain conversational context "
    "across turns."
)

# In-memory store for conversation history
conversation_history = []
MAX_HISTORY = 10


def get_chat_response(user_input):
    if not model:
        return "Gemini API key is not configured."

    try:
        conversation_history.append({"role": "user", "parts": [user_input]})
        if len(conversation_history) > MAX_HISTORY:
            conversation_history.pop(0)

        response = model.generate_content(
            contents=conversation_history,
            generation_config={"system_instruction": SYSTEM_INSTRUCTION},
        )
        reply = response.text
        conversation_history.append({"role": "model", "parts": [reply]})
        return reply
    except Exception:
        return "Support is currently unavailable."


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/query", methods=["POST"])
def query():
    data = request.json
    if not data or "prompt" not in data:
        return jsonify({"error": "No prompt provided."}), 400

    user_input = data["prompt"]
    reply = get_chat_response(user_input)
    return jsonify({"response": reply})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
