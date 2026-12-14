from httpx import AsyncClient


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
