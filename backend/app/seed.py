import asyncio

from app.core.database import engine, session_factory
from app.models.ramp import Ramp


async def main() -> None:
    async with session_factory() as db:
        ramp_1 = Ramp(name="Rampa 1")
        ramp_2 = Ramp(name="Rampa 2")
        ramp_3 = Ramp(name="Rampa 3")
        ramp_4 = Ramp(name="Rampa 4")
        db.add_all([ramp_1, ramp_2, ramp_3, ramp_4])
        await db.commit()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
