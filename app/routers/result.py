from fastapi import APIRouter

from app.schemas import ResultRequest, ResultResponse
from app.services import emulate_external_processing

router = APIRouter(tags=["external"])


@router.post("/result", response_model=ResultResponse)
async def result(payload: ResultRequest) -> ResultResponse:
    value = await emulate_external_processing(payload)
    return ResultResponse(result=value)
