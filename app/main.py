from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import close_pool, init_pool
from app.routers import history, ping, query, result


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_pool()
    yield
    await close_pool()


app = FastAPI(title="Cadastral Query Service", lifespan=lifespan)

app.include_router(ping.router)
app.include_router(query.router)
app.include_router(history.router)
app.include_router(result.router)
