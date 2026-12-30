import os
from pathlib import Path
BASE_DIR = Path(__file__).parent

DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "flights_sample_3m.csv"

DATA_DIR.mkdir(exist_ok=True)