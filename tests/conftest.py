import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def api(monkeypatch):
    activities = {
        "Art Club": {
            "description": "Explore drawing and painting",
            "schedule": "Tuesdays",
            "max_participants": 10,
            "participants": ["existing@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", activities)
    return TestClient(app_module.app), activities
