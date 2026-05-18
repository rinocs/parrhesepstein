"""
Stato condiviso: MongoDB, DataFrame email, flag OCR.
Tutto inizializzato via init_app() o al primo import.
"""
import pandas as pd
from pymongo import MongoClient
from app.config import MONGO_URI, DB_SETTINGS_NAME, DB_INVESTIGATION_NAME

# ── MongoDB ────────────────────────────────────────────────────
mongo_client = MongoClient(MONGO_URI)

db_settings = mongo_client[DB_SETTINGS_NAME]
db_investigation = mongo_client[DB_INVESTIGATION_NAME]

analyses_collection = db_investigation["analyses"]
deep_analyses_collection = db_investigation["deep_analyses"]
syntheses_collection = db_investigation["syntheses"]
searches_collection = db_investigation["searches"]
crew_investigations_collection = db_investigation["crew_investigations"]
merged_investigations_collection = db_investigation["merged_investigations"]
people_collection = db_investigation["people"]
app_settings_collection = db_investigation["app_settings"]

# ── OCR flags ──────────────────────────────────────────────────
OCR_AVAILABLE = False
try:
    from pdf2image import convert_from_bytes  # noqa: F401
    import pytesseract  # noqa: F401
    OCR_AVAILABLE = True
except ImportError:
    print("⚠️  OCR non disponibile. Installa: pip install pytesseract pdf2image")

PYMUPDF_AVAILABLE = False
try:
    import fitz  # noqa: F401
    PYMUPDF_AVAILABLE = True
except ImportError:
    print("⚠️  PyMuPDF non disponibile. Installa: pip install PyMuPDF")

# ── PDF cache ──────────────────────────────────────────────────
pdf_cache = {}


def init_app(app):
    """Hook opzionale per inizializzazioni legate all'app Flask."""
    pass
