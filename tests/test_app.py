import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import os

from src.youtube_api.app import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_headers():
    return {"Authorization": "Bearer test-secret"}


@patch.dict(os.environ, {"MESH_BEARER_SECRET": "test-secret"})
def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "youtube-api"}


@patch.dict(os.environ, {"MESH_BEARER_SECRET": "test-secret"})
def test_unauthorized_request(client):
    response = client.post("/channel", json={
        "credentials": {"api_key": "test-key"},
        "channel_id": "UC_test"
    })
    assert response.status_code == 401


@patch.dict(os.environ, {"MESH_BEARER_SECRET": "test-secret"})
def test_channel_endpoint_structure(client, auth_headers):
    response = client.post("/channel", 
        json={
            "credentials": {"api_key": "test-key"},
            "channel_id": "UC_test"
        },
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "success" in data
    assert "data" in data or "error" in data