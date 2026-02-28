import pickle
import os
from chatbot_engine import chat_with_ai

# ------------------ Safe Path Handling ------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")

if not os.path.exists(MODEL_PATH) or not os.path.exists(VECTORIZER_PATH):
    raise FileNotFoundError("Model or Vectorizer file missing.")

with open(MODEL_PATH, "rb") as f:
    model = pickle.load(f)

with open(VECTORIZER_PATH, "rb") as f:
    vectorizer = pickle.load(f)

print("✅ ML Risk Model Loaded")

# ------------------ AI Risk Analyzer ------------------

def analyze_text(text: str):
    if not text.strip():
        return 0, 0.0, "General Communication"

    text_vector = vectorizer.transform([text])

    prediction = int(model.predict(text_vector)[0])
    probability = float(model.predict_proba(text_vector)[0].max())

    lower = text.lower()

    # ------------------ Hybrid AI Risk Tagging ------------------

    if any(word in lower for word in ["bank", "account", "card", "transfer", "money", "payment", "upi"]):
        risk_type = "Financial Fraud"

    elif any(word in lower for word in ["otp", "password", "login", "verify", "pin", "cvv"]):
        risk_type = "Credential Theft"

    elif "http" in lower or "www" in lower:
        risk_type = "Suspicious Link"

    elif any(word in lower for word in ["urgent", "act now", "limited offer", "immediately"]):
        risk_type = "Social Engineering"

    elif any(word in lower for word in ["lottery", "prize", "won", "winner", "free"]):
        risk_type = "Scam Promotion"

    else:
        risk_type = "General Communication"

    probability = round(probability, 4)

    return prediction, probability, risk_type


# ------------------ Local AI Chatbot ------------------

def ai_chat(message: str):
    """
    Fully local AI chatbot (offline, no API, no billing)
    """
    if not message.strip():
        return "Please enter a valid message."

    try:
        response = chat_with_ai(message)
        return response
    except Exception:
        return "Local AI engine error. Please try again."