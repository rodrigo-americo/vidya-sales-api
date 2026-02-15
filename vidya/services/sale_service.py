from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from vidya.db.mongo import sale_text_collection
from vidya.models.sale import Sale
from vidya.schemas.sale import SaleCreate


async def create_sale(
    db: AsyncSession, sale_data: SaleCreate
) -> Sale:
    sale = Sale(
        product_name=sale_data.product_name,
        category=sale_data.category,
        quantity=sale_data.quantity,
        unit_price=sale_data.unit_price,
        sale_date=sale_data.sale_date,
    )

    db.add(sale)
    await db.commit()
    await db.refresh(sale)
    return sale


async def get_all_sales(
    db: AsyncSession,
    limit: int = 50,
    offset: int = 0,
) -> list[Sale]:
    result = await db.execute(
        select(Sale).limit(limit).offset(offset)
    )
    return result.scalars().all()


async def get_sale_by_id(
    db: AsyncSession, sale_id: int
) -> Sale | None:
    result = await db.execute(
        select(Sale).where(Sale.id == sale_id)
    )
    return result.scalar_one_or_none()


async def update_sale(
    db: AsyncSession, sale_id: int, sale_data: SaleCreate
) -> Sale | None:
    result = await db.execute(
        select(Sale).where(Sale.id == sale_id)
    )
    sale = result.scalar_one_or_none()

    if sale is None:
        return None

    sale.product_name = sale_data.product_name
    sale.category = sale_data.category
    sale.quantity = sale_data.quantity
    sale.unit_price = sale_data.unit_price
    sale.sale_date = sale_data.sale_date

    await db.commit()
    await db.refresh(sale)
    return sale


async def delete_sale_by_id(
    db: AsyncSession, sale_id: int
) -> bool:
    result = await db.execute(
        select(Sale).where(Sale.id == sale_id)
    )
    sale = result.scalar_one_or_none()

    if sale is None:
        return False

    await db.delete(sale)
    await db.commit()
    return True


async def get_sales_by_category(
    db: AsyncSession, sale_category: str
) -> list[Sale]:
    result = await db.execute(
        select(Sale).where(Sale.category == sale_category)
    )
    return result.scalars().all()


async def get_sales_by_period(
    db: AsyncSession,
    sale_period_start: datetime,
    sale_period_end: datetime,
) -> list[Sale]:
    result = await db.execute(
        select(Sale).where(
            Sale.sale_date.between(
                sale_period_start, sale_period_end
            )
        )
    )
    return result.scalars().all()


async def get_total_revenue_filtered(
    db: AsyncSession,
    start: datetime | None = None,
    end: datetime | None = None,
    category: str | None = None,
) -> float:
    query = select(func.sum(Sale.quantity * Sale.unit_price))

    if start and end:
        query = query.where(
            Sale.sale_date.between(start, end)
        )

    if category:
        query = query.where(Sale.category == category)

    result = await db.execute(query)
    total = result.scalar_one_or_none()
    return float(total) if total is not None else 0.0


async def create_sale_text(sale_id: int, text: str):
    doc = {'sale_id': sale_id, 'text': text}
    await sale_text_collection.insert_one(doc)


async def get_texts_by_sale_id(sale_id: int):
    cursor = sale_text_collection.find(
        {'sale_id': sale_id}, {'_id': 0}
    )
    return [doc async for doc in cursor]


async def search_texts(query: str):
    cursor = sale_text_collection.find(
        {'text': {'$regex': query, '$options': 'i'}},
        {'_id': 0},
    )
    return [doc async for doc in cursor]


async def search_sales_by_text(
    db: AsyncSession, query: str
) -> list[Sale]:
    cursor = sale_text_collection.find(
        {'text': {'$regex': query, '$options': 'i'}},
        {'_id': 0, 'sale_id': 1},
    )
    sale_ids = [doc['sale_id'] async for doc in cursor]

    if not sale_ids:
        return []

    result = await db.execute(
        select(Sale).where(Sale.id.in_(sale_ids))
    )
    return result.scalars().all()
