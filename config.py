"""
Shared configuration settings for AuroraAlert.
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Backend settings
BACKEND_HOST = os.getenv("BACKEND_HOST", "0.0.0.0")
BACKEND_PORT = int(os.getenv("BACKEND_PORT", 5000))
BACKEND_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}"

# Frontend settings
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", 8501))

# Model paths
MODEL_DIR = os.path.join(BASE_DIR, "backend", "models")
ENSEMBLE_MODEL_PATH = os.path.join(MODEL_DIR, "ensemble_model.joblib")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.joblib")

# NOAA data endpoints
NOAA_PLASMA_URL = "https://services.swpc.noaa.gov/products/solar-wind/plasma-5-minute.json"
NOAA_MAG_URL = "https://services.swpc.noaa.gov/products/solar-wind/mag-5-minute.json"
NOAA_XRAY_URL = "https://services.swpc.noaa.gov/json/goes/primary/xrays-1-day.json"

# Alert thresholds
MEDIUM_RISK_THRESHOLD = 0.1
HIGH_RISK_THRESHOLD = 0.3

# Update interval (in seconds)
UPDATE_INTERVAL = 300  # 5 minutes