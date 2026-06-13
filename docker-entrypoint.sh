#!/bin/sh
set -e

echo "Waiting for PostgreSQL..."
until python -c "
import asyncio
import asyncpg
import os

async def check():
    conn = await asyncpg.connect(os.environ['DATABASE_URL'])
    await conn.close()

asyncio.run(check())
" 2>/dev/null; do
  sleep 1
done

echo "Running migrations..."
alembic upgrade head

echo "Starting application..."
exec "$@"
