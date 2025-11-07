import os
from pathlib import Path

# Base directory for the app
BASE_DIR = Path(__file__).resolve().parent.parent

# Path where credentials will be stored
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

CREDENTIALS_FILE = DATA_DIR / "credentials.json"

# Default admin credentials (can be changed)
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "1234"
