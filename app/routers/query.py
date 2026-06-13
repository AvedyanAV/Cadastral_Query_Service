from fastapi import APIRouter, HTTPException

from app.database import get_pool
from app.repository import (
    complete_query_record,
    create_query_record,
    fail_query_record,
    get_query_record,
)
from app.schemas import QueryRequest, QueryResponse
from app.services import call_external_server

router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query(payload: QueryRequest) -> QueryResponse:
    pool = get_pool()
    record_id = await create_query_record(pool, payload)

    try:
        external_response = await call_external_server(payload)
        result_value = bool(external_response["result"])
        await complete_query_record(pool, record_id, result_value, external_response)
    except Exception as exc:
        await fail_query_record(pool, record_id, str(exc))
        raise HTTPException(status_code=502, detail=f"External server error: {exc}") from exc

    record = await get_query_record(pool, record_id)
    if record is None or record.result is None or record.completed_at is None:
        raise HTTPException(status_code=500, detail="Failed to load completed query record")

    return QueryResponse(
        id=record.id,
        cadastral_number=record.cadastral_number,
        latitude=record.latitude,
        longitude=record.longitude,
        result=record.result,
        created_at=record.created_at,
        completed_at=record.completed_at,
    )
