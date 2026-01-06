import asyncio
from database import engine, Base
import models

async def create_tables():
    print("database tables creating...")
    async with engine.begin() as conn:

        await conn.run_sync(Base.metadata.create_all)
    print("tables created")

if __name__ == "__main__":
    asyncio.run(create_tables())