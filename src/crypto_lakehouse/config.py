import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

PG_DB_NAME = os.environ["PG_DB_NAME"]
PG_PASSWORD = os.environ["PG_PASSWORD"]
PG_USER = os.environ["PG_USER"]
PG_HOST = os.environ["PG_HOST"]
PG_PORT = int(os.environ["PG_PORT"])
DEMO_API_KEY = os.environ["DEMO_API_KEY"]

API_BINANCE = "https://data-api.binance.vision"
DATA_DIR = Path(__file__).resolve().parents[2] / "data"