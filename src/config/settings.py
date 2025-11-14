# File: src/config/settings.py

"""
Global Configuration Settings.

This module centralizes all application configuration, such as file paths.
"""

import os
from pathlib import Path

# --- Core Paths ---
# Define the absolute path to the project root directory
# (src/config/settings.py -> src/config -> src -> root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# --- Data Directories ---
# Base directory for all data
DATA_DIR = PROJECT_ROOT / "data"
# Directory for raw data (downloaded from Kaggle)
RAW_DATA_DIR = DATA_DIR / "raw"
# Directory for cleaned, processed data
PROCESSED_DATA_DIR = DATA_DIR / "processed"
# Directory for generated reports and visualizations
REPORTS_DIR = DATA_DIR / "reports"

# --- Logging Directory ---
LOGS_DIR = PROJECT_ROOT / "logs"

# --- Kaggle Configuration ---
# Path to the Kaggle API key file (expected in project root)
KAGGLE_CONFIG_FILE = PROJECT_ROOT / "kaggle.json"