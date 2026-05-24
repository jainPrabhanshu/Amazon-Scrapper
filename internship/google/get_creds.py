import os
import pickle

from google_auth_oauthlib.flow import InstalledAppFlow

from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
from settings.config import APP_DIR

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
SERVICE_ACCOUNT_FILE = "imperial-rarity-428211-p5-4d84291880f2.json"


def get_creds(use_service_account = False):
    if use_service_account:
        creds = Credentials.from_service_account_file(
            os.path.join(APP_DIR, SERVICE_ACCOUNT_FILE), scopes=SCOPES
        )
        return creds
    creds = None
    if os.path.exists(os.path.join(APP_DIR, "token.pickle")):
        with open(os.path.join(APP_DIR, "token.pickle"), "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                os.path.join(APP_DIR, "client_secret.json"), SCOPES
            )
            creds = flow.run_local_server(port=8080)
        # Save for future use
        with open(os.path.join(APP_DIR, "token.pickle"), "wb") as token:
            pickle.dump(creds, token)

    return creds
