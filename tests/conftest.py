import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from typing import Generator
import logging  

project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"

if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

try:
    from api.main import app
    from utils.logger import setup_logging  
except ImportError as e:
    print(f"Error: Could not import 'app' or 'setup_logging' in conftest.py.")
    print(f"Details: {e}")
    sys.exit(1)


@pytest.fixture(scope="session", autouse=True)
def setup_test_logging():
    test_log_dir = project_root / "logs" / "test"
    setup_logging(log_dir=test_log_dir, log_level=logging.DEBUG)
    logger = logging.getLogger(__name__)
    logger.info("Logging dikonfigurasi untuk sesi tes pada level DEBUG.")


@pytest.fixture(scope="function")
def client() -> Generator[TestClient, None, None]:
    app.dependency_overrides.clear()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_app():
    app.dependency_overrides.clear()
    yield app
    app.dependency_overrides.clear()