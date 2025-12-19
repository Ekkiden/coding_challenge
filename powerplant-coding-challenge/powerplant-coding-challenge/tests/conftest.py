import sys
from pathlib import Path
from unittest.mock import patch
import configparser
import pytest
from fastapi.testclient import TestClient


# This file is used to set up the test environment for the FastAPI app.


# Add the app directory to the Python path so imports work
project_root = Path(__file__).parent.parent
app_dir = project_root / "app"
sys.path.insert(0, str(app_dir))

# Get absolute path to application.ini
application_ini_path = (app_dir / "application.ini").resolve()

# Store the original read method
_original_read = configparser.ConfigParser.read


def patched_config_read(self, filenames, encoding=None):
    """Patch ConfigParser.read to use absolute path for application.ini."""
    if isinstance(filenames, str):
        filenames = [filenames]
    
    # Replace relative "application.ini" with absolute path
    patched_filenames = [
        str(application_ini_path) if filename == "application.ini" else filename
        for filename in filenames
    ]
    
    # Call original read method with patched filenames
    return _original_read(self, patched_filenames, encoding=encoding)


# Patch ConfigParser.read before importing modules that use it
# Apply patch permanently (no context manager needed for test environment)
_patcher = patch.object(configparser.ConfigParser, 'read', patched_config_read)
_patcher.start()

from main import app
@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def example_payloads_dir():
    """Return the path to the example payloads directory."""
    return project_root / "example_payloads"

