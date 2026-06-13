import asyncio
import random

import httpx

from app.config import settings
from app.schemas import QueryRequest, ResultRequest


async def call_external_server(payload: QueryRequest) -> dict:
    request_body = ResultRequest(
        cadastral_number=payload.cadastral_number,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    async with httpx.AsyncClient(timeout=settings.external_timeout) as client:
        response = await client.post(
            settings.external_server_url,
            json=request_body.model_dump(),
        )
        response.raise_for_status()
        return response.json()


async def emulate_external_processing(payload: ResultRequest) -> bool:
    delay = random.uniform(settings.result_min_delay, settings.result_max_delay)
    await asyncio.sleep(delay)
    return random.choice([True, False])
