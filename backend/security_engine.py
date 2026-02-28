from cryptography.fernet import Fernet
import os

# Keep key stable across reloads (saved to a local file)
KEY_FILE = "secret.key"

def _load_or_create_key() -> bytes:
    # Option 1: Use environment variable (best)
    env_key = os.getenv("NEUROSHIELD_SECRET_KEY")
    if env_key:
        return env_key.encode()

    # Option 2: Use local file (good for hackathon demo)
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()

    # Create new key and save it
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    return key

_SECRET_KEY = _load_or_create_key()
_cipher = Fernet(_SECRET_KEY)

def encrypt_message(message: str) -> str:
    if not isinstance(message, str):
        message = str(message)
    return _cipher.encrypt(message.encode("utf-8")).decode("utf-8")

def decrypt_message(token: str) -> str:
    if not isinstance(token, str):
        token = str(token)
    return _cipher.decrypt(token.encode("utf-8")).decode("utf-8")