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
