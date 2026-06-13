from fastapi import APIRouter, Query

from app.database import get_pool
from app.repository import get_history
from app.schemas import HistoryItem

router = APIRouter(tags=["history"])


@router.get("/history", response_model=list[HistoryItem])
async def history(
    cadastral_number: str | None = Query(default=None, min_length=1),
) -> list[HistoryItem]:
    pool = get_pool()
    return await get_history(pool, cadastral_number=cadastral_number)
