import os

import requests
from dotenv import load_dotenv

from settings.config import APP_DIR

path = os.path.join(APP_DIR, ".env")
load_dotenv(path)

AMAZON_REFRESH_TOKEN = os.getenv("REFRESH_TOKEN")
AMAZON_CLIENT_ID = os.getenv("AMAZON_CLIENT_ID")
AMAZON_CLIENT_SECRET = os.getenv("AMAZON_CLIENT_SECRET")

# Check if credentials are None or empty
if not all([AMAZON_REFRESH_TOKEN, AMAZON_CLIENT_ID, AMAZON_CLIENT_SECRET]):
    raise ValueError(
        "Missing required Amazon credentials. Please check your credentials.env file."
    )

# Debug prints
print("Checking credentials:")
print(f"Refresh Token exists: {bool(AMAZON_REFRESH_TOKEN)}")
print(f"Client ID exists: {bool(AMAZON_CLIENT_ID)}")
print(f"Client Secret exists: {bool(AMAZON_CLIENT_SECRET)}")

print("Amazon Credentials Loaded Successfully")


def get_access_token():
    url = "https://api.amazon.com/auth/o2/token"
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": AMAZON_REFRESH_TOKEN,
        "client_id": AMAZON_CLIENT_ID,
        "client_secret": AMAZON_CLIENT_SECRET,
    }
    response = requests.post(url, data=payload)

    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        print("Error:", response.text)
        return None
