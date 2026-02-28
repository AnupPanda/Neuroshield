const BACKEND_URL = "http://localhost:8000";

let isAnalyzing = false;
let isChatting = false;


// ================= Analyzer =================
async function analyzeText() {
    if (isAnalyzing) return;

    const text = document.getElementById("userText").value.trim();
    if (!text) {
        alert("Please enter some text to analyze.");
        return;
    }

    isAnalyzing = true;

    try {
        const response = await fetch(`${BACKEND_URL}/analyze`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });

        const data = await response.json();

        document.getElementById("resultBox").style.display = "block";
        document.getElementById("status").innerText = data.prediction || "N/A";
        document.getElementById("risk").innerText = data.risk_level || "N/A";
        document.getElementById("action").innerText = data.action || "N/A";
        document.getElementById("confidence").innerText = data.confidence || "0";
        document.getElementById("hash").innerText = data.hashed || "";

    } catch {
        alert("Analyzer backend not running.");
    }

    isAnalyzing = false;
}


// ================= 🔐 SAVE TO HISTORY =================
async function saveToHistory() {
    const text = document.getElementById("userText").value.trim();

    if (!text) {
        alert("Nothing to save.");
        return;
    }

    try {
        const response = await fetch(`${BACKEND_URL}/save-history`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: text })
        });

        const data = await response.json();

        if (data.status === "SAVED") {
            alert("Encrypted message saved successfully.");
        } else {
            alert("Failed to save.");
        }

    } catch {
        alert("History service not available.");
    }
}


// ================= 📜 LOAD HISTORY =================
async function loadHistory() {
    try {
        const response = await fetch(`${BACKEND_URL}/history`);
        const data = await response.json();

        const historyBox = document.getElementById("historyBox");
        historyBox.innerHTML = "";

        if (!data.history || data.history.length === 0) {
            historyBox.innerHTML = "<p>No history found.</p>";
            historyBox.style.display = "block";
            return;
        }

        data.history.forEach((item, index) => {

            const wrapper = document.createElement("div");
            wrapper.style.marginBottom = "12px";
            wrapper.style.padding = "8px";
            wrapper.style.borderBottom = "1px solid rgba(0,255,255,0.2)";

            const encryptedText = document.createElement("div");
            encryptedText.innerText = "🔒 " + item.encrypted_message;
            encryptedText.style.fontSize = "12px";
            encryptedText.style.wordBreak = "break-all";

            const decryptBtn = document.createElement("button");
            decryptBtn.innerText = "Decrypt";
            decryptBtn.style.marginTop = "6px";
            decryptBtn.onclick = () => decryptMessage(item.encrypted_message, wrapper);

            wrapper.appendChild(encryptedText);
            wrapper.appendChild(decryptBtn);

            historyBox.appendChild(wrapper);
        });

        historyBox.style.display = "block";

    } catch {
        alert("Could not load history.");
    }
}


// ================= 🔓 DECRYPT =================
async function decryptMessage(encryptedMessage, container) {

    try {
        const response = await fetch(`${BACKEND_URL}/decrypt`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ encrypted_message: encryptedMessage })
        });

        const data = await response.json();

        if (data.status === "OK") {

            const decryptedDiv = document.createElement("div");
            decryptedDiv.innerText = "🔓 " + data.decrypted;
            decryptedDiv.style.marginTop = "6px";
            decryptedDiv.style.color = "#00ffff";
            decryptedDiv.style.fontSize = "14px";

            container.appendChild(decryptedDiv);

        } else {
            alert("Decryption failed.");
        }

    } catch {
        alert("Decryption service unavailable.");
    }
}


// ================= Chatbot =================
async function sendChat() {
    if (isChatting) return;

    const input = document.getElementById("chatInput");
    const msg = input.value.trim();
    if (!msg) return;

    const chatBox = document.getElementById("chatBox");

    const userDiv = document.createElement("div");
    userDiv.className = "user-msg";
    userDiv.innerText = "🧑 " + msg;
    chatBox.appendChild(userDiv);

    input.value = "";
    chatBox.scrollTop = chatBox.scrollHeight;

    const typingDiv = document.createElement("div");
    typingDiv.className = "bot-msg";
    typingDiv.innerText = "🤖 Neuro Shield is typing...";
    chatBox.appendChild(typingDiv);

    isChatting = true;

    try {
        const response = await fetch(`${BACKEND_URL}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: msg })
        });

        const data = await response.json();
        typingDiv.remove();

        const botDiv = document.createElement("div");
        botDiv.className = "bot-msg";
        botDiv.innerText = "🤖 " + (data.reply || "No response.");
        chatBox.appendChild(botDiv);

        chatBox.scrollTop = chatBox.scrollHeight;

    } catch {
        typingDiv.innerText = "🤖 AI service unavailable.";
    }

    isChatting = false;
}


// ================= Utilities =================
function clearText() {
    document.getElementById("userText").value = "";
    document.getElementById("resultBox").style.display = "none";
}


// ================= Auto Scroll =================
document.addEventListener("DOMContentLoaded", () => {

    if (window.location.hash === "#chatbot") {
        const chatbot = document.getElementById("chatbot");
        if (chatbot) {
            chatbot.scrollIntoView({ behavior: "smooth" });
        }
    }

    const chatInput = document.getElementById("chatInput");
    if (chatInput) {
        chatInput.addEventListener("keypress", function (e) {
            if (e.key === "Enter") {
                e.preventDefault();
                sendChat();
            }
        });
    }

});