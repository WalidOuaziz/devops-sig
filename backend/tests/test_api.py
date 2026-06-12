import pytest
from httpx import AsyncClient
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))
from main import app


@pytest.fixture
def client():
    return AsyncClient(app=app, base_url="http://test")


@pytest.mark.asyncio
async def test_health(client):
    async with client as ac:
        resp = await ac.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_create_and_list_poi(client):
    payload = {
        "name": "Test Point",
        "category": "test",
        "longitude": 2.3,
        "latitude": 48.8,
        "description": "A test point",
    }
    async with client as ac:
        create_resp = await ac.post("/api/v1/pois", json=payload)
    assert create_resp.status_code == 201
    data = create_resp.json()
    assert data["name"] == "Test Point"

    async with client as ac:
        list_resp = await ac.get("/api/v1/pois?category=test")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) >= 1


@pytest.mark.asyncio
async def test_search_pois(client):
    params = {"lat": 48.85, "lon": 2.3, "radius_km": 50}
    async with client as ac:
        resp = await ac.get("/api/v1/pois/search", params=params)
    assert resp.status_code == 200
