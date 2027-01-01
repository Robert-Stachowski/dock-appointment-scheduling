import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import engine, session_factory
from app.models.ramp import Ramp

RAMP_NAMES = ["Rampa 1", "Rampa 2", "Rampa 3", "Rampa 4"]


async def seed_ramps(db: AsyncSession) -> None:
    query = await db.execute(select(Ramp.name))
    existing_names = query.scalars().all()
    for name in RAMP_NAMES:
        if name not in existing_names:
            db.add(Ramp(name=name))


async def main() -> None:
    async with session_factory() as db:
        await seed_ramps(db)
        await db.commit()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
