"""
Pytest configuration and shared fixtures for the Flask application tests.
"""
import sys
from pathlib import Path

import pytest

# Add the parent directory to the path before importing the application modules.
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app  # noqa: E402
from config import TestingConfig  # noqa: E402


@pytest.fixture
def app():
    """Create a Flask app configured for testing."""
    app = create_app()
    app.config.from_object(TestingConfig)

    return app


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test CLI runner for the app."""
    return app.test_cli_runner()
