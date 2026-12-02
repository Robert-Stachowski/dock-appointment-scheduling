from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.carrier import Carrier
from app.schemas.carrier import CarrierRegistration, CarrierResponse
from app.services.carrier import register_carrier

router = APIRouter(prefix="/carriers", tags=["carriers"])


@router.post(
    "/register", response_model=CarrierResponse, status_code=status.HTTP_201_CREATED
)
async def register(
    carrier_data: CarrierRegistration, db: Annotated[AsyncSession, Depends(get_db)]
) -> Carrier:

    carrier = await register_carrier(db, carrier_data)
    return carrier
