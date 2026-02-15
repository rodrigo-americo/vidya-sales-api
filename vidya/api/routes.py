from datetime import datetime
from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from vidya.db.postgres import get_db
from vidya.schemas.sale import SaleCreate, SaleRead
from vidya.services.sale_service import (
    create_sale,
    create_sale_text,
    delete_sale_by_id,
    get_all_sales,
    get_sale_by_id,
    get_sales_by_category,
    get_sales_by_period,
    get_texts_by_sale_id,
    get_total_revenue_filtered,
    search_sales_by_text,
    search_texts,
    update_sale,
)

router = APIRouter(prefix='/sales', tags=['sales'])


@router.get('', response_model=list[SaleRead])
async def get_sales(
    category: str | None = None,
    start: datetime | None = None,
    end: datetime | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    if category:
        return await get_sales_by_category(db, category)

    if start and end:
        return await get_sales_by_period(db, start, end)

    return await get_all_sales(db, limit=limit, offset=offset)


@router.post('', status_code=HTTPStatus.CREATED, response_model=SaleRead)
async def create(
    sale: SaleCreate, db: AsyncSession = Depends(get_db)
):
    return await create_sale(db, sale)


@router.get('/analytics/total-revenue')
async def total_revenue(
    start: datetime | None = None,
    end: datetime | None = None,
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await get_total_revenue_filtered(db, start, end, category)


@router.get('/texts/search')
async def text_search(
    q: str = Query(min_length=1, max_length=200),
):
    return await search_texts(q)


@router.get('/texts/search/sales', response_model=list[SaleRead])
async def text_search_sales(
    q: str = Query(min_length=1, max_length=200),
    db: AsyncSession = Depends(get_db),
):
    return await search_sales_by_text(db, q)


@router.post('/text/{id}')
async def create_text(id: int, text: str):
    return await create_sale_text(id, text)


@router.get('/{id}', response_model=SaleRead)
async def get_sale(
    id: int, db: AsyncSession = Depends(get_db)
):
    sale = await get_sale_by_id(db, id)
    if sale is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail='Sale not found',
        )
    return sale


@router.put('/{id}', response_model=SaleRead)
async def update(
    id: int,
    sale: SaleCreate,
    db: AsyncSession = Depends(get_db),
):
    updated = await update_sale(db, id, sale)
    if updated is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail='Sale not found',
        )
    return updated


@router.delete('/{id}', status_code=HTTPStatus.NO_CONTENT)
async def delete(
    id: int, db: AsyncSession = Depends(get_db)
):
    deleted = await delete_sale_by_id(db, id)
    if not deleted:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail='Sale not found',
        )


@router.get('/{id}/texts')
async def get_texts(id: int):
    return await get_texts_by_sale_id(id)
