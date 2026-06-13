import os

import asyncpg
import pytest
from httpx import ASGITransport, AsyncClient

from app.config import settings
from app.main import app


@pytest.fixture(autouse=True)
def fast_external_delays(monkeypatch):
    monkeypatch.setattr(settings, "result_min_delay", 0.01)
    monkeypatch.setattr(settings, "result_max_delay", 0.02)
    monkeypatch.setattr(settings, "external_server_url", "http://testserver/result")


@pytest.fixture
async def db_pool():
    database_url = os.getenv("DATABASE_URL", settings.database_url)
    pool = await asyncpg.create_pool(dsn=database_url, min_size=1, max_size=5)
    yield pool
    await pool.close()


@pytest.fixture
async def prepared_db(db_pool):
    await db_pool.execute(
        """
        CREATE TABLE IF NOT EXISTS query_history (
            id SERIAL PRIMARY KEY,
            cadastral_number VARCHAR(255) NOT NULL,
            latitude DOUBLE PRECISION NOT NULL,
            longitude DOUBLE PRECISION NOT NULL,
            request_data JSONB NOT NULL,
            response_data JSONB,
            result BOOLEAN,
            status VARCHAR(50) NOT NULL DEFAULT 'pending',
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            completed_at TIMESTAMPTZ
        )
        """
    )
    await db_pool.execute("TRUNCATE TABLE query_history RESTART IDENTITY")
    return db_pool


@pytest.fixture
def patch_database_pool(db_pool, monkeypatch):
    async def fake_init_pool():
        import app.database as db_module

        db_module._pool = db_pool
        return db_pool

    async def fake_close_pool():
        return None

    monkeypatch.setattr("app.database.init_pool", fake_init_pool)
    monkeypatch.setattr("app.database.close_pool", fake_close_pool)


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest.fixture
async def db_client(prepared_db, patch_database_pool):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
