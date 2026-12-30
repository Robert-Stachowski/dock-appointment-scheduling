import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import verify_password
from app.models.account import Account
from app.models.carrier import Carrier
from app.models.enum_type import AccountRole


def carrier_payload(**changes: str) -> dict[str, str]:
    payload = {
        "email": "Jan@Firma.PL",
        "password": "tajne haslo 1",
        "password_confirm": "tajne haslo 1",
        "company_name": "  Trans-Pol  ",
        "address": "ul. Magazynowa 5, Łódź",
        "nip": "1234567890",
        "phone": "600100200",
    }
    payload.update(changes)
    return payload


async def test_register_carrier_returns_201(client: AsyncClient) -> None:
    response = await client.post("/carriers/register", json=carrier_payload())

    assert response.status_code == 201, response.json()


async def test_register_carrier_returns_409_for_email_in_different_case(
    client: AsyncClient,
) -> None:
    first = await client.post(
        "/carriers/register", json=carrier_payload(email="Jan@Firma.PL")
    )

    assert first.status_code == 201, first.json()

    second = await client.post(
        "/carriers/register",
        json=carrier_payload(email="jan@Firma.PL", nip="2222222222", phone="100100200"),
    )

    assert second.status_code == 409, second.json()
    assert second.json()["field"] == "email"


async def test_register_carrier_returns_409_for_duplicate_nip(
    client: AsyncClient,
) -> None:
    first = await client.post("/carriers/register", json=carrier_payload())

    assert first.status_code == 201, first.json()

    second = await client.post(
        "/carriers/register",
        json=carrier_payload(email="ola@firma.pl", phone="100100100"),
    )

    assert second.status_code == 409, second.json()
    assert second.json()["field"] == "nip"


async def test_register_carrier_returns_409_for_duplicate_phone(
    client: AsyncClient,
) -> None:
    first = await client.post(
        "/carriers/register",
        json=carrier_payload(email="ola@firma.pl", nip="1111111111"),
    )

    assert first.status_code == 201, first.json()

    second = await client.post(
        "/carriers/register",
        json=carrier_payload(email="jan@firma.pl", nip="2222222222"),
    )

    assert second.status_code == 409, second.json()
    assert second.json()["field"] == "phone"


async def test_register_carrier_leaves_no_orphan_account_after_nip_conflict(
    client: AsyncClient,
) -> None:
    first = await client.post("/carriers/register", json=carrier_payload())

    assert first.status_code == 201, first.json()

    second = await client.post(
        "/carriers/register",
        json=carrier_payload(email="ola@firma.pl", phone="123456789"),
    )

    assert second.status_code == 409, second.json()
    assert second.json()["field"] == "nip"

    third = await client.post(
        "/carriers/register",
        json=carrier_payload(email="ola@firma.pl", nip="3333333333", phone="987654321"),
    )

    assert third.status_code == 201, third.json()


async def test_register_carrier_saves_expected_data(
    client: AsyncClient, connection: AsyncConnection
) -> None:
    payload = carrier_payload()
    response = await client.post("/carriers/register", json=payload)

    assert response.status_code == 201, response.json()

    result_account = await connection.execute(select(Account))
    account = result_account.one()

    assert account.email == "jan@firma.pl"
    assert account.role == AccountRole.CARRIER
    assert account.is_active is False
    assert account.created_at is not None
    assert account.hashed_password != payload["password"]
    assert verify_password(payload["password"], account.hashed_password)

    result_carrier = await connection.execute(select(Carrier))
    carrier = result_carrier.one()

    assert carrier.company_name == "Trans-Pol"
    assert carrier.nip == payload["nip"]
    assert carrier.phone == payload["phone"]
    assert carrier.address == payload["address"]
    assert carrier.account_id == account.id


@pytest.mark.parametrize(
    ("changes", "loc"),
    [
        ({"email": "zly"}, ["body", "email"]),
        ({"nip": "123456789"}, ["body", "nip"]),
        ({"password": "aaa", "password_confirm": "aaa"}, ["body", "password"]),
        ({"role": "admin"}, ["body", "role"]),
        ({"password_confirm": "inne haslo 1"}, ["body"]),
    ],
)
async def test_register_carrier_returns_422_for_invalid_data(
    client: AsyncClient, changes: dict[str, str], loc: list[str]
) -> None:

    response = await client.post("/carriers/register", json=carrier_payload(**changes))
    assert response.status_code == 422, response.json()
    assert response.json()["detail"][0]["loc"] == loc
