import json
from datetime import datetime, timezone
from typing import Any

import asyncpg

from app.schemas import HistoryItem, QueryRequest


def _row_to_history_item(row: asyncpg.Record) -> HistoryItem:
    return HistoryItem(
        id=row["id"],
        cadastral_number=row["cadastral_number"],
        latitude=row["latitude"],
        longitude=row["longitude"],
        request_data=json.loads(row["request_data"])
        if isinstance(row["request_data"], str)
        else row["request_data"],
        response_data=(
            json.loads(row["response_data"])
            if row["response_data"] and isinstance(row["response_data"], str)
            else row["response_data"]
        ),
        result=row["result"],
        status=row["status"],
        created_at=row["created_at"],
        completed_at=row["completed_at"],
    )


async def create_query_record(pool: asyncpg.Pool, payload: QueryRequest) -> int:
    request_data = payload.model_dump()
    row = await pool.fetchrow(
        """
        INSERT INTO query_history (
            cadastral_number, latitude, longitude, request_data, status
        )
        VALUES ($1, $2, $3, $4::jsonb, 'pending')
        RETURNING id
        """,
        payload.cadastral_number,
        payload.latitude,
        payload.longitude,
        json.dumps(request_data),
    )
    return row["id"]


async def complete_query_record(
    pool: asyncpg.Pool,
    record_id: int,
    result: bool,
    response_data: dict[str, Any],
) -> None:
    completed_at = datetime.now(timezone.utc)
    await pool.execute(
        """
        UPDATE query_history
        SET result = $2,
            response_data = $3::jsonb,
            status = 'completed',
            completed_at = $4
        WHERE id = $1
        """,
        record_id,
        result,
        json.dumps(response_data),
        completed_at,
    )


async def fail_query_record(
    pool: asyncpg.Pool,
    record_id: int,
    error_message: str,
) -> None:
    completed_at = datetime.now(timezone.utc)
    response_data = {"error": error_message}
    await pool.execute(
        """
        UPDATE query_history
        SET response_data = $2::jsonb,
            status = 'failed',
            completed_at = $3
        WHERE id = $1
        """,
        record_id,
        json.dumps(response_data),
        completed_at,
    )


async def get_query_record(pool: asyncpg.Pool, record_id: int) -> HistoryItem | None:
    row = await pool.fetchrow(
        """
        SELECT id, cadastral_number, latitude, longitude,
               request_data, response_data, result, status,
               created_at, completed_at
        FROM query_history
        WHERE id = $1
        """,
        record_id,
    )
    if row is None:
        return None
    return _row_to_history_item(row)


async def get_history(
    pool: asyncpg.Pool,
    cadastral_number: str | None = None,
) -> list[HistoryItem]:
    if cadastral_number:
        rows = await pool.fetch(
            """
            SELECT id, cadastral_number, latitude, longitude,
                   request_data, response_data, result, status,
                   created_at, completed_at
            FROM query_history
            WHERE cadastral_number = $1
            ORDER BY created_at DESC
            """,
            cadastral_number,
        )
    else:
        rows = await pool.fetch(
            """
            SELECT id, cadastral_number, latitude, longitude,
                   request_data, response_data, result, status,
                   created_at, completed_at
            FROM query_history
            ORDER BY created_at DESC
            """
        )
    return [_row_to_history_item(row) for row in rows]
