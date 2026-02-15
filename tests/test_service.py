from datetime import datetime, timezone

from vidya.schemas.sale import SaleCreate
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


def _make_sale_data(**overrides):
    defaults = {
        'product_name': 'Produto',
        'category': 'Geral',
        'quantity': 1,
        'unit_price': 100.0,
        'sale_date': datetime(
            2026, 1, 15, 10, 0, tzinfo=timezone.utc
        ),
    }
    defaults.update(overrides)
    return SaleCreate(**defaults)


async def test_create_and_get_sale(session):
    sale = await create_sale(session, _make_sale_data())
    assert sale.id is not None
    assert sale.product_name == 'Produto'

    found = await get_sale_by_id(session, sale.id)
    assert found is not None
    assert found.id == sale.id


async def test_get_sale_by_id_not_found(session):
    result = await get_sale_by_id(session, 9999)
    assert result is None


async def test_get_all_sales_with_pagination(session):
    for i in range(5):
        await create_sale(
            session,
            _make_sale_data(product_name=f'Item {i}'),
        )

    all_sales = await get_all_sales(session)
    assert len(all_sales) == 5

    page = await get_all_sales(session, limit=2, offset=0)
    assert len(page) == 2

    page2 = await get_all_sales(session, limit=2, offset=2)
    assert len(page2) == 2


async def test_update_sale_service(session):
    sale = await create_sale(session, _make_sale_data())

    updated = await update_sale(
        session,
        sale.id,
        _make_sale_data(
            product_name='Atualizado', quantity=5
        ),
    )
    assert updated is not None
    assert updated.product_name == 'Atualizado'
    assert updated.quantity == 5


async def test_update_sale_not_found(session):
    result = await update_sale(
        session, 9999, _make_sale_data()
    )
    assert result is None


async def test_delete_sale_service(session):
    sale = await create_sale(session, _make_sale_data())

    deleted = await delete_sale_by_id(session, sale.id)
    assert deleted is True

    deleted_again = await delete_sale_by_id(session, sale.id)
    assert deleted_again is False


async def test_get_sales_by_category_service(session):
    await create_sale(
        session, _make_sale_data(category='Eletronicos')
    )
    await create_sale(
        session, _make_sale_data(category='Bebidas')
    )

    result = await get_sales_by_category(
        session, 'Eletronicos'
    )
    assert len(result) == 1
    assert result[0].category == 'Eletronicos'


async def test_get_sales_by_period_service(session):
    await create_sale(
        session,
        _make_sale_data(
            sale_date=datetime(
                2026, 1, 15, tzinfo=timezone.utc
            )
        ),
    )
    await create_sale(
        session,
        _make_sale_data(
            sale_date=datetime(
                2026, 3, 15, tzinfo=timezone.utc
            )
        ),
    )

    result = await get_sales_by_period(
        session,
        datetime(2026, 1, 1, tzinfo=timezone.utc),
        datetime(2026, 1, 31, tzinfo=timezone.utc),
    )
    assert len(result) == 1


async def test_total_revenue_service(session):
    await create_sale(
        session,
        _make_sale_data(quantity=10, unit_price=50.0),
    )

    total = await get_total_revenue_filtered(session)
    assert total == 500.0


async def test_total_revenue_with_filters(session):
    await create_sale(
        session,
        _make_sale_data(
            category='A',
            quantity=10,
            unit_price=10.0,
            sale_date=datetime(
                2026, 1, 15, tzinfo=timezone.utc
            ),
        ),
    )
    await create_sale(
        session,
        _make_sale_data(
            category='B',
            quantity=5,
            unit_price=20.0,
            sale_date=datetime(
                2026, 3, 15, tzinfo=timezone.utc
            ),
        ),
    )

    total_a = await get_total_revenue_filtered(
        session, category='A'
    )
    assert total_a == 100.0

    total_jan = await get_total_revenue_filtered(
        session,
        start=datetime(2026, 1, 1, tzinfo=timezone.utc),
        end=datetime(2026, 1, 31, tzinfo=timezone.utc),
    )
    assert total_jan == 100.0


async def test_total_revenue_empty(session):
    total = await get_total_revenue_filtered(session)
    assert total == 0.0


class AsyncIterator:
    def __init__(self, items):
        self.items = iter(items)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return next(self.items)
        except StopIteration:
            raise StopAsyncIteration


async def test_create_sale_text_service(mock_mongo):
    await create_sale_text(1, 'Texto de teste')
    mock_mongo.insert_one.assert_called_once_with(
        {'sale_id': 1, 'text': 'Texto de teste'}
    )


async def test_get_texts_by_sale_id_service(mock_mongo):
    mock_mongo.find.return_value = AsyncIterator(
        [{'sale_id': 1, 'text': 'Texto'}]
    )
    result = await get_texts_by_sale_id(1)
    assert len(result) == 1


async def test_search_texts_service(mock_mongo):
    mock_mongo.find.return_value = AsyncIterator(
        [{'sale_id': 1, 'text': 'elogiou'}]
    )
    result = await search_texts('elogiou')
    assert len(result) == 1


async def test_search_sales_by_text_service(
    session, mock_mongo
):
    sale = await create_sale(session, _make_sale_data())

    mock_mongo.find.return_value = AsyncIterator(
        [{'sale_id': sale.id}]
    )
    result = await search_sales_by_text(session, 'produto')
    assert len(result) == 1
    assert result[0].id == sale.id


async def test_search_sales_by_text_empty(
    session, mock_mongo
):
    mock_mongo.find.return_value = AsyncIterator([])
    result = await search_sales_by_text(
        session, 'inexistente'
    )
    assert result == []
