from httpx import AsyncClient


async def test_register_carrier_returns_201(client: AsyncClient) -> None:
    response = await client.post(
        "/carriers/register",
        json={
            "email": "Jan@Firma.PL",
            "password": "tajne haslo 1",
            "password_confirm": "tajne haslo 1",
            "company_name": "  Trans-Pol  ",
            "address": "ul. Magazynowa 5, Łódź",
            "nip": "1234567890",
            "phone": "600100200",
        },
    )

    assert response.status_code == 201, response.json()


async def test_register_carrier_returns_409_for_email_in_different_case(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/carriers/register",
        json={
            "email": "Jan@Firma.PL",
            "password": "tajne haslo 1",
            "password_confirm": "tajne haslo 1",
            "company_name": "  Trans-Pol  ",
            "address": "ul. Magazynowa 5, Łódź",
            "nip": "1234567890",
            "phone": "600100200",
        },
    )

    assert response.status_code == 201, response.json()

    response_duplicate_email = await client.post(
        "/carriers/register",
        json={
            "email": "jan@Firma.PL",
            "password": "tajne haslo 1",
            "password_confirm": "tajne haslo 1",
            "company_name": "  Trans-Pol  ",
            "address": "ul. Magazynowa 5, Łódź",
            "nip": "0987654321",
            "phone": "100100200",
        },
    )

    assert response_duplicate_email.status_code == 409, response_duplicate_email.json()
    assert response_duplicate_email.json()["field"] == "email"


async def test_register_carrier_returns_409_for_duplicate_nip(
    client: AsyncClient,
) -> None:
    first = await client.post(
        "/carriers/register",
        json={
            "email": "jan@Firma.PL",
            "password": "tajne haslo 1",
            "password_confirm": "tajne haslo 1",
            "company_name": "  Trans-Pol  ",
            "address": "ul. Magazynowa 5, Łódź",
            "nip": "1234567890",
            "phone": "600100200",
        },
    )

    assert first.status_code == 201, first.json()

    second = await client.post(
        "/carriers/register",
        json={
            "email": "ola@Firma.PL",
            "password": "tajne haslo 1",
            "password_confirm": "tajne haslo 1",
            "company_name": "  Trans-Pol  ",
            "address": "ul. Magazynowa 5, Łódź",
            "nip": "1234567890",
            "phone": "100100200",
        },
    )

    assert second.status_code == 409, second.json()
    assert second.json()["field"] == "nip"


async def test_register_carrier_returns_409_for_duplicate_phone(
    client: AsyncClient,
) -> None:
    first = await client.post(
        "/carriers/register",
        json={
            "email": "jan@Firma.PL",
            "password": "tajne haslo 1",
            "password_confirm": "tajne haslo 1",
            "company_name": "  Trans-Pol  ",
            "address": "ul. Magazynowa 5, Łódź",
            "nip": "1234567890",
            "phone": "600100200",
        },
    )

    assert first.status_code == 201, first.json()

    second = await client.post(
        "/carriers/register",
        json={
            "email": "ola@Firma.PL",
            "password": "tajne haslo 1",
            "password_confirm": "tajne haslo 1",
            "company_name": "  Trans-Pol  ",
            "address": "ul. Magazynowa 5, Łódź",
            "nip": "1111111111",
            "phone": "600100200",
        },
    )

    assert second.status_code == 409, second.json()
    assert second.json()["field"] == "phone"
