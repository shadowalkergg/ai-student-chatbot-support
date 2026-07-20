import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

app = Flask(__name__)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("Missing GEMINI_API_KEY in environment variables or .env file.")

client = genai.Client(api_key=api_key)

SYSTEM_INSTRUCTION = """
You are "Campus Assistant," a helpful AI support chatbot for university students. 
Provide clear, friendly, and concise answers regarding campus life, study tips, schedules, and academic guidance.
Keep your responses conversational and under 3-4 sentences when possible.
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True)
    
    if not payload or "message" not in payload:
        return jsonify({"reply": "Invalid request. Message content is required."}), 400

    user_message = payload["message"].strip()
    if not user_message:
        return jsonify({"reply": "Please enter a valid message."}), 400

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
            )
        )

        reply = response.text if response.text else "I couldn't process that response."

    except Exception as e:
        app.logger.error(f"Gemini API Error: {str(e)}")
        reply = "Sorry, I ran into an error generating a response. Please try again in a moment."

    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
