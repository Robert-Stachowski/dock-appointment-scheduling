from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


class AccountRegistration(BaseModel):
    model_config = ConfigDict(str_min_length=2, extra="forbid")

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    password_confirm: str

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()

    @model_validator(mode="after")
    def passwords_must_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError("Hasła muszą być jednakowe")
        return self


class AccountResponse(BaseModel):
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
