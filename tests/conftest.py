"""
Pytest configuration file.

This file defines shared fixtures for use across the entire test suite.
"""

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from typing import Generator

project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

try:
    from api.main import app
except ImportError as e:
    print(f"Error: Could not import 'app' from 'api.main' in conftest.py.")
    print(f"Details: {e}")
    sys.exit(1)


@pytest.fixture(scope="function")
def client() -> Generator[TestClient, None, None]:
    """
    Creates a FastAPI TestClient instance for API testing.
    
    This fixture is scoped to "function", meaning it will be created
    fresh for each test. This ensures dependency_overrides are isolated.
    """
    # Clear any existing overrides before each test
    app.dependency_overrides.clear()
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Clear overrides after each test
    app.dependency_overrides.clear()


@pytest.fixture
def test_app():
    """
    Fixture that provides direct access to the FastAPI app instance.
    
    Useful when tests need to override dependencies.
    """
    app.dependency_overrides.clear()
    yield app
    app.dependency_overrides.clear()