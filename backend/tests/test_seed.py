from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.config import settings
from app.core.security import verify_password
from app.models.account import Account
from app.models.enum_type import AccountRole
from app.models.ramp import Ramp
from app.seed import RAMP_NAMES, seed_admin_account, seed_ramps, seed_system_account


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


async def test_seed_admin_account_creates_active_admin(session: AsyncSession) -> None:
    await seed_admin_account(session)

    query = await session.execute(
        select(Account).where(Account.email == settings.admin_email)
    )
    account = query.scalar_one()

    assert account.role == AccountRole.ADMIN
    assert account.is_active is True
    assert verify_password(
        settings.admin_password.get_secret_value(), account.hashed_password
    )


async def test_seed_system_account_creates_inactive_account(
    session: AsyncSession,
) -> None:
    await seed_system_account(session)

    query = await session.execute(
        select(Account).where(Account.email == constants.SYSTEM_EMAIL)
    )
    account = query.scalar_one()

    assert account.role == AccountRole.SYSTEM
    assert account.is_active is False


async def test_seed_accounts_twice_does_not_duplicate(session: AsyncSession) -> None:
    await seed_system_account(session)
    await seed_system_account(session)
    await seed_admin_account(session)
    await seed_admin_account(session)

    query = await session.execute(select(Account.email))
    emails = query.scalars().all()

    assert sorted(emails) == sorted([constants.SYSTEM_EMAIL, settings.admin_email])
