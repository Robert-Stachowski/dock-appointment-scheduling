from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.exceptions import DuplicateException
from app.models.account import Account
from app.models.carrier import Carrier
from app.models.enum_type import AccountRole
from app.schemas.carrier import CarrierRegistration

DUPLICATE_ERRORS = {
    "accounts_email_key": ("Konto z tym adresem e-mail", "email"),
    "carriers_nip_key": ("Przewoźnik z tym NIP-em", "nip"),
    "carriers_phone_key": ("Przewoźnik z tym numerem telefonu", "phone"),
}


async def register_carrier(db: AsyncSession, data: CarrierRegistration) -> Carrier:
    new_account = Account(
        email=data.email,
        hashed_password=hash_password(data.password),
        role=AccountRole.CARRIER,
    )

    new_carrier = Carrier(
        account=new_account,
        company_name=data.company_name,
        address=data.address,
        nip=data.nip,
        phone=data.phone,
    )
    db.add(new_carrier)

    try:
        await db.flush()
    except IntegrityError as e:
        for constraint, value in DUPLICATE_ERRORS.items():
            if constraint in str(e.orig):
                resource, field = value
                raise DuplicateException(resource, field) from e
        raise

    return new_carrier
