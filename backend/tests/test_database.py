from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


async def test_uses_test_database(connection: AsyncConnection) -> None:
    query = await connection.execute(text("SELECT current_database()"))
    result = query.scalar_one()

    assert result == "dock_appointment_scheduling_test"
