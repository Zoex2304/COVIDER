# File: run.py

"""
Application entry point.

This script starts the FastAPI server with proper configuration.
"""

import sys
from pathlib import Path
import uvicorn

# Add src to Python path
root_dir = Path(__file__).resolve().parent
src_dir = root_dir / "src"
sys.path.insert(0, str(src_dir))

try:
    from api.main import app
    from utils.logger import setup_logging
except ImportError as e:
    print(f"Error: Failed to import modules from 'src'.")
    print(f"Details: {e}")
    sys.exit(1)

# Configure logging
setup_logging()

if __name__ == "__main__":
    print("=" * 60)
    print("Starting COVID-19 Data Processing API")
    print("=" * 60)
    print(f"Server: http://127.0.0.1:8000")
    print(f"API Docs: http://127.0.0.1:8000/docs")
    print(f"Redoc: http://127.0.0.1:8000/redoc")
    print("=" * 60)
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )