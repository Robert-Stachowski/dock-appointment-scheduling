import asyncio
import secrets

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.config import settings
from app.core.database import engine, session_factory
from app.core.security import hash_password
from app.models.account import Account
from app.models.enum_type import AccountRole
from app.models.ramp import Ramp

RAMP_NAMES = ["Rampa 1", "Rampa 2", "Rampa 3", "Rampa 4"]


async def seed_ramps(db: AsyncSession) -> None:
    query = await db.execute(select(Ramp.name))
    existing_names = query.scalars().all()
    for name in RAMP_NAMES:
        if name not in existing_names:
            db.add(Ramp(name=name))


async def seed_system_account(db: AsyncSession) -> None:
    query = await db.execute(
        select(Account).where(Account.email == constants.SYSTEM_EMAIL)
    )
    system_account = query.scalar_one_or_none()
    if system_account is None:
        db.add(
            Account(
                email=constants.SYSTEM_EMAIL,
                role=AccountRole.SYSTEM,
                hashed_password=hash_password(secrets.token_hex(32)),
            )
        )


async def seed_admin_account(db: AsyncSession) -> None:
    query = await db.execute(
        select(Account).where(Account.email == settings.admin_email)
    )
    admin_account = query.scalar_one_or_none()
    if admin_account is None:
        db.add(
            Account(
                email=settings.admin_email,
                role=AccountRole.ADMIN,
                is_active=True,
                hashed_password=hash_password(
                    settings.admin_password.get_secret_value()
                ),
            )
        )


async def main() -> None:
    async with session_factory() as db:
        await seed_ramps(db)
        await seed_system_account(db)
        await seed_admin_account(db)
        await db.commit()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
