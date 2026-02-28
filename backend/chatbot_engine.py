import os
import datetime
from groq import Groq
from dotenv import load_dotenv

# ======================================================
# 1. LOAD ENV VARIABLES
# ======================================================

load_dotenv()  # Load variables from .env file

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found in environment variables.")

# Initialize Groq Client
client = Groq(api_key=GROQ_API_KEY)
MODEL_NAME = "llama-3.3-70b-versatile"

print("✅ Neuro Shield Chatbot Engine Active (Secure Mode)")

# ======================================================
# 2. CHAT HISTORY (MEMORY)
# ======================================================

current_date = datetime.date.today().strftime("%B %d, %Y")

chat_history = [
    {
        "role": "system",
        "content": (
            f"You are the Neuro Shield AI, a specialized cybersecurity assistant. "
            f"Today's date is {current_date}. You are operating in the year 2026. "
            "The current Prime Minister of India is Narendra Modi (born Sept 17, 1950, currently 75 years old). "
            "Provide accurate, technical, and professional cybersecurity advice. "
            "Always be concise and avoid unnecessary apologies about knowledge cutoffs."
        )
    }
]

# ======================================================
# 3. CORE FUNCTION
# ======================================================

def chat_with_ai(user_message: str) -> str:
    """
    Handles communication with Groq and manages memory.
    Called by FastAPI @app.post('/chat')
    """
    global chat_history

    try:
        if not user_message or not user_message.strip():
            return "Please type a message."

        # Add user message
        chat_history.append({"role": "user", "content": user_message})

        # Sliding window memory (System + last 10 messages)
        if len(chat_history) > 12:
            chat_history = [chat_history[0]] + chat_history[-10:]

        # Call Groq API
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=chat_history,
            temperature=0.6,
            max_tokens=1024,
            top_p=1
        )

        ai_response = completion.choices[0].message.content.strip()

        # Save AI response
        chat_history.append({"role": "assistant", "content": ai_response})

        return ai_response

    except Exception as e:
        error_str = str(e)
        print(f"⚠️ API Error: {error_str}")

        if "429" in error_str:
            return "System busy. Please wait a few seconds before your next question."

        return "I'm having trouble connecting to my neural engine. Please try again shortly."

# ======================================================
# 4. RESET FUNCTION
# ======================================================

def reset_chat():
    """Clears conversation memory."""
    global chat_history
    chat_history = [chat_history[0]]
    return "Chat history has been cleared."