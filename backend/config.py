"""
TalentLens – Configuration & Firebase Initialization
"""
import os
import firebase_admin
from firebase_admin import credentials, firestore, storage
from dotenv import load_dotenv

load_dotenv()

# ── Environment Variables ──────────────────────────────────────────────────────
FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH", "serviceAccountKey.json")
FIREBASE_STORAGE_BUCKET    = os.getenv("FIREBASE_STORAGE_BUCKET", "")
JWT_SECRET_KEY             = os.getenv("JWT_SECRET_KEY", "talentlens-dev-secret")
JWT_ALGORITHM              = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRY_HOURS           = int(os.getenv("JWT_EXPIRY_HOURS", "24"))
ADMIN_USERNAME             = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD             = os.getenv("ADMIN_PASSWORD", "talentlens123")
TESSERACT_CMD              = os.getenv("TESSERACT_CMD", r"C:/Program Files/Tesseract-OCR/tesseract.exe")

# ── Firebase Initialization ────────────────────────────────────────────────────
_firebase_initialized = False
db = None
bucket = None

def init_firebase():
    global _firebase_initialized, db, bucket
    if _firebase_initialized:
        return db, bucket
    try:
        if os.path.exists(FIREBASE_CREDENTIALS_PATH):
            cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
            firebase_admin.initialize_app(cred, {"storageBucket": FIREBASE_STORAGE_BUCKET})
        else:
            # Use default application credentials (e.g., env var GOOGLE_APPLICATION_CREDENTIALS)
            firebase_admin.initialize_app(options={"storageBucket": FIREBASE_STORAGE_BUCKET})
        db     = firestore.client()
        bucket = storage.bucket() if FIREBASE_STORAGE_BUCKET else None
        _firebase_initialized = True
        print("✅ Firebase initialized successfully")
    except Exception as e:
        print(f"⚠️  Firebase initialization failed: {e}")
        print("   Running in DEMO MODE without Firebase persistence.")
    return db, bucket

def get_db():
    global db
    if db is None:
        init_firebase()
    return db

def get_bucket():
    global bucket
    if bucket is None:
        init_firebase()
    return bucket
