"""One-time credential setup using StoreMySecret. Do not share this after editing."""
from pathlib import Path
from urllib.parse import quote
import json
import os
import requests

# Change only the values inside these double quotes.
STORE_USERNAME = "ENTER_YOUR_USERNAME"
STORE_PASSWORD = "ENTER_YOUR_PASSWORD"
STORE_DATA_NAME = "token"

STORE_BASE_URL = "https://hitesh0404.pythonanywhere.com"


def setup_api_key() -> None:
    if (STORE_USERNAME == "ENTER_YOUR_USERNAME" or
            STORE_PASSWORD == "ENTER_YOUR_PASSWORD" or not STORE_DATA_NAME):
        raise ValueError("Edit username, password and data name in setup.py")

    url = f"{STORE_BASE_URL}/api/data/{quote(STORE_DATA_NAME, safe='')}"
    response = requests.post(
        url,
        json={"username": STORE_USERNAME, "password": STORE_PASSWORD},
        timeout=30,
    )
    response.raise_for_status()
    api_key = response.text.strip()
    if not api_key:
        raise ValueError("StoreMySecret returned an empty token")

    env_path = Path(__file__).resolve().parent / ".env"
    env_path.write_text(f"GOOGLE_API_KEY={json.dumps(api_key)}\n", encoding="utf-8")
    os.chmod(env_path, 0o600)
    print("Gemini API key saved to local .env (key not displayed).")


if __name__ == "__main__":
    setup_api_key()
