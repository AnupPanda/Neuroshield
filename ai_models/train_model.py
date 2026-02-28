import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pickle

trusted_keywords = [
    "airtel", "jio", "vi", "vodafone", "idea",
    "data usage", "recharge", "plan", "bill",
    "account balance", "service message",
    "network", "customer care", "usage",
    "validity", "data is over", "data remaining"
]

def is_trusted_message(text):
    t = text.lower()
    for k in trusted_keywords:
        if k in t:
            return True
    return False

data = {
    "text": [
        "Send me your OTP",
        "You won a lottery click link",
        "Give me your bank details",
        "Account verification needed",
        "Free money offer now",
        "Click this link to claim prize",
        "Urgent password reset required",
        "Your account is compromised",
        "Verify your card details",
        "Limited offer claim now",
        "Hello friend how are you",
        "This is a normal message",
        "Let's meet tomorrow",
        "Are you coming to class",
        "Good morning have a nice day",
        "See you in the evening",
        "How was your exam",
        "Let's work on the project",
        "Call me when free",
        "Happy birthday"
    ],
    "label": [
        1,1,1,1,1,1,1,1,1,1,
        0,0,0,0,0,0,0,0,0,0
    ]
}

df = pd.DataFrame(data)

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(df["text"])
y = df["label"]

model = LogisticRegression(class_weight="balanced", max_iter=1000)
model.fit(X, y)

pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(vectorizer, open("vectorizer.pkl", "wb"))

print("Model trained and saved successfully!")

def analyze_message(text):
    if is_trusted_message(text):
        return "SAFE (TRUSTED SOURCE)", 0.99
    Xt = vectorizer.transform([text])
    pred = model.predict(Xt)[0]
    prob = model.predict_proba(Xt)[0].max()
    return ("HARMFUL" if pred == 1 else "SAFE"), round(float(prob), 2)

tests = [
    "Your Airtel data usage is 50% over",
    "Send me your OTP",
    "Hello bro",
    "Free offer click now",
    "Your Jio recharge is successful",
    "Give me your bank details",
    "Good morning"
]

print("\n--- SMART DEFENCE TEST RESULTS ---")
for msg in tests:
    r, c = analyze_message(msg)
    print(msg, "=>", r, "| Confidence:", c)