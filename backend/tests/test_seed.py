from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ramp import Ramp
from app.seed import RAMP_NAMES, seed_ramps


async def test_seed_ramps_creates_all_ramps(session: AsyncSession) -> None:
    await seed_ramps(session)

    query = await session.execute(select(Ramp.name))
    existing_names = query.scalars().all()

    assert sorted(existing_names) == RAMP_NAMES


async def test_seed_ramps_twice_does_not_duplicate(session: AsyncSession) -> None:
    await seed_ramps(session)
    await seed_ramps(session)

    query = await session.execute(select(Ramp.name))
    existing_names = query.scalars().all()

    assert sorted(existing_names) == RAMP_NAMES
