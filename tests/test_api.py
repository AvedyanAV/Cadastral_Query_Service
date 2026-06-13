import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_ping(client: AsyncClient):
    response = await client.get("/ping")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_result_returns_boolean(client: AsyncClient):
    response = await client.post(
        "/result",
        json={
            "cadastral_number": "77:01:0001001:1001",
            "latitude": 55.7558,
            "longitude": 37.6173,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert "result" in body
    assert isinstance(body["result"], bool)


@pytest.mark.asyncio
async def test_query_validation(client: AsyncClient):
    response = await client.post(
        "/query",
        json={
            "cadastral_number": "",
            "latitude": 55.7558,
            "longitude": 37.6173,
        },
    )
    assert response.status_code == 422


@pytest.mark.integration
@pytest.mark.asyncio
async def test_query_saves_and_returns_result(db_client: AsyncClient):
    payload = {
        "cadastral_number": "77:01:0001001:1001",
        "latitude": 55.7558,
        "longitude": 37.6173,
    }
    response = await db_client.post("/query", json=payload)
    assert response.status_code == 200

    body = response.json()
    assert body["cadastral_number"] == payload["cadastral_number"]
    assert body["latitude"] == payload["latitude"]
    assert body["longitude"] == payload["longitude"]
    assert isinstance(body["result"], bool)
    assert body["id"] >= 1
    assert body["created_at"] is not None
    assert body["completed_at"] is not None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_history_returns_all_records(db_client: AsyncClient):
    payload = {
        "cadastral_number": "77:01:0001001:1001",
        "latitude": 55.7558,
        "longitude": 37.6173,
    }
    await db_client.post("/query", json=payload)
    await db_client.post(
        "/query",
        json={
            "cadastral_number": "50:02:0002002:2002",
            "latitude": 59.9343,
            "longitude": 30.3351,
        },
    )

    response = await db_client.get("/history")
    assert response.status_code == 200
    history = response.json()
    assert len(history) == 2
    assert history[0]["status"] == "completed"
    assert history[0]["request_data"]["cadastral_number"] in {
        payload["cadastral_number"],
        "50:02:0002002:2002",
    }


@pytest.mark.integration
@pytest.mark.asyncio
async def test_history_filter_by_cadastral_number(db_client: AsyncClient):
    cadastral_number = "77:01:0001001:1001"
    payload = {
        "cadastral_number": cadastral_number,
        "latitude": 55.7558,
        "longitude": 37.6173,
    }
    await db_client.post("/query", json=payload)
    await db_client.post(
        "/query",
        json={
            "cadastral_number": "50:02:0002002:2002",
            "latitude": 59.9343,
            "longitude": 30.3351,
        },
    )

    response = await db_client.get("/history", params={"cadastral_number": cadastral_number})
    assert response.status_code == 200
    history = response.json()
    assert len(history) == 1
    assert history[0]["cadastral_number"] == cadastral_number
