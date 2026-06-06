import os
import secrets
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
DATABASE = BASE_DIR / "shop.db"
SECRET_KEY = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
