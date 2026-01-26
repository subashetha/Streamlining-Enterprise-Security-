import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Data Paths
    DATA_DIR = os.getenv("DATA_DIR", "./data")
    OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./output")
    
    # Model Settings
    SPACY_MODEL = os.getenv("SPACY_MODEL", "en_core_web_sm")
    
    # Anomaly Detection Thresholds
    MAX_RETRIES_THRESHOLD = int(os.getenv("MAX_RETRIES_THRESHOLD", "3"))
    OFF_HOURS_START = int(os.getenv("OFF_HOURS_START", "22"))
    OFF_HOURS_END = int(os.getenv("OFF_HOURS_END", "6"))
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

config = Config()
