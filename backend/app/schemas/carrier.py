from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app import constants
from app.schemas.account import AccountRegistration

Trimmed = Annotated[str, StringConstraints(strip_whitespace=True)]


class CarrierRegistration(AccountRegistration):
    company_name: Trimmed = Field(max_length=100)
    address: Trimmed = Field(max_length=150)
    nip: Trimmed = Field(pattern=f"^[0-9]{{{constants.NIP_LENGTH}}}$")
    phone: Trimmed = Field(max_length=20)


class CarrierResponse(BaseModel):
    id: int
    is_active: bool
    email: EmailStr
    company_name: str
    address: str
    nip: str
    phone: str

    model_config = ConfigDict(from_attributes=True)
