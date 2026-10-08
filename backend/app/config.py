import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
APP_TITLE = os.getenv("APP_TITLE", "Computer Science Learning Visualizer")
SECRET_KEY = os.getenv("SECRET_KEY", "development-secret-key")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///project_dev.db")
