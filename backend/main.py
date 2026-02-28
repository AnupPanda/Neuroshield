from fastapi import FastAPI, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import io
import base64
import torch
from PIL import Image, ImageDraw
from transformers import DetrImageProcessor, DetrForObjectDetection

from ai_engine import analyze_text
from chatbot_engine import chat_with_ai
from risk_engine import risk_score
from privacy import anonymize

# ✅ NEW: encryption for History feature
from security_engine import encrypt_message, decrypt_message

app = FastAPI(title="Neuro Shield Backend")

# ✅ NEW: in-memory encrypted history (clears if server restarts)
history_store = []

# ------------------ CORS ------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------ Load Vision Model ------------------
print("🔄 Loading DETR Vision Model...")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

processor = DetrImageProcessor.from_pretrained("facebook/detr-resnet-50")
vision_model = DetrForObjectDetection.from_pretrained("facebook/detr-resnet-50").to(device)

print("✅ Vision Model Ready")

# ------------------ Health Check ------------------
@app.get("/")
def home():
    return {
        "status": "running",
        "service": "Neuro Shield Backend"
    }

# ------------------ Analyzer API ------------------
@app.post("/analyze")
async def analyze(request: Request):
    try:
        body = await request.json()
        original_text = body.get("text", "").strip()

        if not original_text:
            return {
                "prediction": "INVALID",
                "confidence": 0,
                "risk_type": "None",
                "risk_level": "NONE",
                "action": "Please enter text",
                "hashed": ""
            }

        hashed_text = anonymize(original_text)
        prediction, probability, risk_type = analyze_text(original_text)
        risk_level = risk_score(prediction, probability)

        if risk_level == "HIGH RISK":
            action = "Block message immediately. Do not click links."
        elif risk_level == "MEDIUM RISK":
            action = "Verify sender before acting."
        elif risk_level == "LOW RISK":
            action = "Low threat detected. Stay alert."
        else:
            action = "No action required."

        status = "HARMFUL" if prediction == 1 else "SAFE"

        return {
            "prediction": status,
            "confidence": round(float(probability), 2),
            "risk_type": risk_type,
            "risk_level": risk_level,
            "action": action,
            "hashed": hashed_text
        }

    except Exception as e:
        return {
            "prediction": "ERROR",
            "confidence": 0,
            "risk_type": "System Error",
            "risk_level": "UNKNOWN",
            "action": "Backend processing error.",
            "hashed": "",
            "error": str(e)
        }

# ------------------ Chatbot API ------------------
@app.post("/chat")
async def chat(request: Request):
    try:
        body = await request.json()
        message = body.get("message", "").strip()

        if not message:
            return {"reply": "Please type a message."}

        reply = chat_with_ai(message)
        return {"reply": reply}

    except Exception as e:
        return {
            "reply": "AI service error. Please try again.",
            "error": str(e)
        }

# ------------------ File Scan API (MASK PERSON / KNIFE / GUN) ------------------
@app.post("/scan-file")
async def scan_file(file: UploadFile = File(...)):
    try:
        contents = await file.read()

        if not contents:
            return {"status": "INVALID", "reason": "Empty file"}

        if not (file.content_type and file.content_type.startswith("image/")):
            return {"status": "UNSUPPORTED", "reason": "Only image files supported"}

        image = Image.open(io.BytesIO(contents)).convert("RGB")

        inputs = processor(images=image, return_tensors="pt").to(device)

        with torch.no_grad():
            outputs = vision_model(**inputs)

        target_sizes = torch.tensor([image.size[::-1]]).to(device)

        results = processor.post_process_object_detection(
            outputs,
            target_sizes=target_sizes,
            threshold=0.7
        )[0]

        draw = ImageDraw.Draw(image)
        detected = []

        for score, label, box in zip(results["scores"], results["labels"], results["boxes"]):
            label_name = vision_model.config.id2label[label.item()].lower()

            if label_name in ["person", "knife", "gun"]:
                detected.append(label_name)
                box = [int(i) for i in box.tolist()]
                draw.rectangle(box, fill="black")  # (kept exactly same as your code)

        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        masked_base64 = base64.b64encode(buffered.getvalue()).decode()

        return {
            "status": "MASKED" if detected else "SAFE",
            "masked_objects": detected,
            "masked_image": masked_base64
        }

    except Exception as e:
        return {"status": "ERROR", "reason": str(e)}

# ============================================================
# ✅ NEW: ENCRYPTED HISTORY APIs (Simple + Hackathon Friendly)
# ============================================================

@app.post("/save-history")
async def save_history(request: Request):
    """
    Stores only encrypted text in memory.
    """
    body = await request.json()
    message = body.get("message", "").strip()

    if not message:
        return {"status": "INVALID", "reason": "Empty message"}

    encrypted = encrypt_message(message)

    history_store.append({
        "encrypted_message": encrypted
    })

    return {"status": "SAVED"}

@app.get("/history")
def get_history():
    """
    Returns encrypted history only (no original text).
    """
    return {"history": history_store}

@app.post("/decrypt")
async def decrypt_api(request: Request):
    """
    Decrypts one encrypted item on demand.
    """
    body = await request.json()
    encrypted = body.get("encrypted_message", "").strip()

    if not encrypted:
        return {"status": "INVALID", "reason": "Empty encrypted_message"}

    try:
        decrypted = decrypt_message(encrypted)
        return {"status": "OK", "decrypted": decrypted}
    except Exception:
        return {"status": "INVALID", "reason": "Decryption failed (wrong key or corrupted data)"}