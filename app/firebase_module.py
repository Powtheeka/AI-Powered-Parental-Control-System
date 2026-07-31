import firebase_admin
from firebase_admin import credentials
from pathlib import Path

def initialize_firebase():
    # Check if Firebase is already initialized
    if not firebase_admin._apps:
        print("Initializing Firebase...")

        # Since the JSON is in the same folder as this file
        cred_path = Path(__file__).resolve().parent / "service-account-key.json"

        # Verify the file exists
        if not cred_path.exists():
            raise FileNotFoundError(f"Firebase credentials not found at: {cred_path}")

        # Initialize Firebase
        cred = credentials.Certificate(str(cred_path))
        firebase_admin.initialize_app(cred)
        print("✅ Firebase initialized successfully.")
    else:
        print("⚠️ Firebase already initialized. Skipping re-initialization.")
