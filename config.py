
import os
from pathlib import Path
from dotenv import load_dotenv

# Project ka main folder
BASE_DIR = Path(__file__).resolve().parent

# .env file load karein
load_dotenv(BASE_DIR / ".env")

# PostgreSQL database settings
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "smartbank_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}

# Check karein ke password available hai
if not DB_CONFIG["password"]:
    raise ValueError(
        "Database password missing hai. .env file check karein."
    )
