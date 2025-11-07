import json
import hashlib
from .config import CREDENTIALS_FILE, DEFAULT_USERNAME, DEFAULT_PASSWORD

def hash_password(password: str) -> str:
    """Hash password using SHA256."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def create_default_credentials():
    """Create default admin credentials if file not exists."""
    if not CREDENTIALS_FILE.exists():
        creds = {
            "username": DEFAULT_USERNAME,
            "password": hash_password(DEFAULT_PASSWORD)
        }
        with open(CREDENTIALS_FILE, "w") as f:
            json.dump(creds, f)

def verify_login(username: str, password: str) -> bool:
    """Verify username and password."""
    if not CREDENTIALS_FILE.exists():
        create_default_credentials()

    with open(CREDENTIALS_FILE, "r") as f:
        creds = json.load(f)

    return (
        username == creds.get("username") and
        hash_password(password) == creds.get("password")
    )
