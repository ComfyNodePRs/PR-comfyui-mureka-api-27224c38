""" Pytest configuration and shared fixtures """

import json
from pathlib import Path

import pytest

# Constants
AUTHENTICATION_FILE_PATH = Path(__file__).parent.parent / "authentication.json"


@pytest.fixture(scope="session")
def authentication():
    """ Load authentication credentials from authentication.json """
    if not AUTHENTICATION_FILE_PATH.exists():
        raise FileNotFoundError(
            f"Authentication file not found: {AUTHENTICATION_FILE_PATH}"
        )

    try:
        with open(AUTHENTICATION_FILE_PATH, 'r', encoding='utf-8') as file:
            auth_data = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in authentication file {AUTHENTICATION_FILE_PATH}: {exc}"
        ) from exc

    return auth_data
