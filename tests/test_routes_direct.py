"""Direct route function tests for coverage of async routes."""

from datetime import datetime, timezone
from http import HTTPStatus

import pytest
from fastapi import HTTPException

from vidya.api.routes import (
    create_text,
    delete,
    get_sale,
    get_texts,
    update,
)
from vidya.schemas.sale import SaleCreate
from vidya.services.sale_service import create_sale


async def test_get_sale_direct(session):
    sale_data = SaleCreate(
        product_name='Direct',
        category='Test',
        quantity=1,
        unit_price=10.0,
        sale_date=datetime(
            2026, 1, 1, tzinfo=timezone.utc
        ),
    )
    sale = await create_sale(session, sale_data)

    result = await get_sale(sale.id, session)
    assert result.product_name == 'Direct'


async def test_get_sale_direct_not_found(session):
    with pytest.raises(HTTPException) as exc:
        await get_sale(9999, session)
    assert exc.value.status_code == HTTPStatus.NOT_FOUND


async def test_update_direct(session):
    sale_data = SaleCreate(
        product_name='Original',
        category='Test',
        quantity=1,
        unit_price=10.0,
        sale_date=datetime(
            2026, 1, 1, tzinfo=timezone.utc
        ),
    )
    sale = await create_sale(session, sale_data)

    updated_data = SaleCreate(
        product_name='Updated',
        category='Test',
        quantity=2,
        unit_price=20.0,
        sale_date=datetime(
            2026, 1, 1, tzinfo=timezone.utc
        ),
    )
    result = await update(sale.id, updated_data, session)
    assert result.product_name == 'Updated'


async def test_update_direct_not_found(session):
    sale_data = SaleCreate(
        product_name='Ghost',
        category='Test',
        quantity=1,
        unit_price=10.0,
        sale_date=datetime(
            2026, 1, 1, tzinfo=timezone.utc
        ),
    )
    with pytest.raises(HTTPException) as exc:
        await update(9999, sale_data, session)
    assert exc.value.status_code == HTTPStatus.NOT_FOUND


async def test_delete_direct(session):
    sale_data = SaleCreate(
        product_name='ToDelete',
        category='Test',
        quantity=1,
        unit_price=10.0,
        sale_date=datetime(
            2026, 1, 1, tzinfo=timezone.utc
        ),
    )
    sale = await create_sale(session, sale_data)
    await delete(sale.id, session)


async def test_delete_direct_not_found(session):
    with pytest.raises(HTTPException) as exc:
        await delete(9999, session)
    assert exc.value.status_code == HTTPStatus.NOT_FOUND


async def test_get_texts_direct(mock_mongo):
    from tests.test_sales import AsyncIterator

    mock_mongo.find.return_value = AsyncIterator(
        [{'sale_id': 1, 'text': 'Test'}]
    )
    result = await get_texts(1)
    assert len(result) == 1


async def test_create_text_direct(mock_mongo):
    await create_text(1, 'Texto direto')
    mock_mongo.insert_one.assert_called_once()
