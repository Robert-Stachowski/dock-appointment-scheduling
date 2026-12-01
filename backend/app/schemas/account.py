from typing import Self

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class AccountRegistration(BaseModel):
    model_config = ConfigDict(str_min_length=2, extra="forbid")
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    password_confirm: str

    @model_validator(mode="after")
    def passwords_must_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError("Hasła muszą byc jednakowe")
        return self
