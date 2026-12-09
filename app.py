import os, json, re
import cv2
import numpy as np
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
app = Flask(__name__)

# If this model name gives an error, copy a current Gemini Flash name from Google AI Studio
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)

ANALYZE_SYSTEM = """You are Cyri, a phishing analysis assistant.
Look at the content given (email text or a URL) for phishing signs:
urgency, impersonation, requests for passwords/OTP/money, mismatched or odd links, spelling tricks.
Reply with ONLY a JSON object, no extra text, in this form:
{"category": "likely phishing" | "needs caution" | "likely legitimate",
 "reasons": ["short reason 1", "short reason 2"],
 "advice": "one short safe next step"}
Never claim something is guaranteed safe."""

CHAT_SYSTEM = """You are Cyri, a friendly cybersecurity assistant.
Use the earlier analysis to answer follow-up questions in simple words.
Give safe advice (e.g. verify through the official website or phone number you find yourself).
Never claim anything is guaranteed safe. Stay on cybersecurity topics."""


def decode_qr(file_storage):
    data = np.frombuffer(file_storage.read(), np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        return None
    text, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    return text or None


def analyze(content):
    reply = llm.invoke([("system", ANALYZE_SYSTEM), ("human", content)]).content
    if isinstance(reply, list):  # some versions return blocks
        reply = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in reply)
    match = re.search(r"\{.*\}", reply, re.DOTALL)
    try:
        return json.loads(match.group(0))
    except Exception:
        return {"category": "needs caution",
                "reasons": ["Could not read the AI result clearly."],
                "advice": "Do not click links; verify through official channels."}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze_route():
    extracted = None
    if "qr" in request.files and request.files["qr"].filename:
        extracted = decode_qr(request.files["qr"])
        if not extracted:
            return jsonify({"error": "No QR code found in that image."}), 400
        content = "URL from QR code: " + extracted
    else:
        content = (request.form.get("text") or "").strip()
        if not content:
            return jsonify({"error": "Please paste some text or upload a QR image."}), 400
    try:
        result = analyze(content[:5000])
    except Exception as e:
        return jsonify({"error": f"AI error: {e}"}), 500
    result["extracted"] = extracted
    return jsonify(result)


@app.route("/chat", methods=["POST"])
def chat_route():
    body = request.get_json(force=True)
    messages = [("system", CHAT_SYSTEM + "\n\nEarlier analysis: " + json.dumps(body.get("analysis", {})))]
    for m in body.get("history", [])[-10:]:
        messages.append(("human" if m["role"] == "user" else "ai", m["content"]))
    messages.append(("human", body.get("question", "")))
    try:
        reply = llm.invoke(messages).content
        if isinstance(reply, list):
            reply = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in reply)
    except Exception as e:
        return jsonify({"reply": f"AI error: {e}"}), 500
    return jsonify({"reply": reply.replace("**", "").replace("`", "")})


if __name__ == "__main__":
    app.run(debug=True)
