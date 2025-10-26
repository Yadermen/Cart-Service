from fastapi import APIRouter, HTTPException, status
from typing import List
from app.carts.service.exchange_rate.currency import CurrencyCRUD
from app.carts.schemas.currency import (
    CurrencyCreate,
    CurrencyUpdate,
    CurrencyResponse
)

router = APIRouter(
    prefix="/currency",
    tags=["Currency"]
)


@router.post(
    "/create",
    response_model=CurrencyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create currency",
    description="Creates a new currency in the system"
)
async def create_currency(currency: CurrencyCreate):
    try:
        result = await CurrencyCRUD.create_currency(currency)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/get-all-active",
    response_model=List[CurrencyResponse],
    summary="Get all active currencies",
    description="Returns a list of all active currencies"
)
async def get_all_active_currencies():
    currencies = await CurrencyCRUD.get_all_active()
    return currencies


@router.get(
    "/get-by-id/{currency_id}",
    response_model=CurrencyResponse,
    summary="Get currency by ID",
    description="Returns currency by its ID"
)
async def get_currency_by_id(currency_id: int):
    currency = await CurrencyCRUD.get_currency_by_id(currency_id)

    if not currency:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Currency not found"
        )

    return currency


@router.put(
    "/update/{currency_id}",
    response_model=CurrencyResponse,
    summary="Update currency",
    description="Updates currency data by its ID"
)
async def update_currency(currency_id: int, currency_update: CurrencyUpdate):
    try:
        result = await CurrencyCRUD.update_currency(currency_id, currency_update)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Currency not found"
            )

        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
@router.patch(
    "/activate/{currency_id}",
    response_model=CurrencyResponse,
    summary="Activate currency",
    description="Activates currency (makes it active)"
)
async def deactivate_currency(currency_id: int):
    try:
        result = await CurrencyCRUD.activate_currency(currency_id)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Currency not found"
            )

        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.patch(
    "/deactivate/{currency_id}",
    response_model=CurrencyResponse,
    summary="Deactivate currency",
    description="Deactivates currency (makes it inactive)"
)
async def deactivate_currency(currency_id: int):
    try:
        result = await CurrencyCRUD.deactivate_currency(currency_id)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Currency not found"
            )

        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.patch(
    "/set-default/{currency_id}",
    response_model=CurrencyResponse,
    summary="Set default currency",
    description="Sets currency as default currency"
)
async def set_default_currency(currency_id: int):
    try:
        result = await CurrencyCRUD.set_default_currency(currency_id)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Currency not found"
            )

        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/get-default",
    response_model=CurrencyResponse,
    summary="Get default currency",
    description="Returns the currency set as default"
)
async def get_default_currency():
    default_currency = await CurrencyCRUD.get_default_currency()

    if not default_currency:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Default currency not set"
        )

    return default_currency