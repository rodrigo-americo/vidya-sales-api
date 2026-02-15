from http import HTTPStatus


async def test_create_sale(client):
    response = await client.post(
        '/sales',
        json={
            'product_name': 'Notebook',
            'category': 'Eletronicos',
            'quantity': 2,
            'unit_price': 3500.00,
            'sale_date': '2026-01-15T10:00:00Z',
        },
    )
    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data['product_name'] == 'Notebook'
    assert data['id'] is not None


async def test_list_sales(client):
    await client.post(
        '/sales',
        json={
            'product_name': 'Mouse',
            'category': 'Perifericos',
            'quantity': 5,
            'unit_price': 50.00,
            'sale_date': '2026-01-10T10:00:00Z',
        },
    )

    response = await client.get('/sales')
    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert len(data) >= 1


async def test_get_sale_by_id(client):
    create = await client.post(
        '/sales',
        json={
            'product_name': 'Teclado',
            'category': 'Perifericos',
            'quantity': 3,
            'unit_price': 120.00,
            'sale_date': '2026-01-12T10:00:00Z',
        },
    )
    sale_id = create.json()['id']

    response = await client.get(f'/sales/{sale_id}')
    assert response.status_code == HTTPStatus.OK
    assert response.json()['product_name'] == 'Teclado'


async def test_get_sale_not_found(client):
    response = await client.get('/sales/9999')
    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_update_sale(client):
    create = await client.post(
        '/sales',
        json={
            'product_name': 'Monitor',
            'category': 'Eletronicos',
            'quantity': 1,
            'unit_price': 1200.00,
            'sale_date': '2026-01-20T10:00:00Z',
        },
    )
    sale_id = create.json()['id']

    response = await client.put(
        f'/sales/{sale_id}',
        json={
            'product_name': 'Monitor 4K',
            'category': 'Eletronicos',
            'quantity': 2,
            'unit_price': 1500.00,
            'sale_date': '2026-01-20T10:00:00Z',
        },
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json()['product_name'] == 'Monitor 4K'
    assert response.json()['quantity'] == 2


async def test_update_sale_not_found(client):
    response = await client.put(
        '/sales/9999',
        json={
            'product_name': 'Fantasma',
            'category': 'Nada',
            'quantity': 1,
            'unit_price': 1.00,
            'sale_date': '2026-01-01T10:00:00Z',
        },
    )
    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_delete_sale(client):
    create = await client.post(
        '/sales',
        json={
            'product_name': 'Webcam',
            'category': 'Perifericos',
            'quantity': 1,
            'unit_price': 200.00,
            'sale_date': '2026-01-25T10:00:00Z',
        },
    )
    sale_id = create.json()['id']

    response = await client.delete(f'/sales/{sale_id}')
    assert response.status_code == HTTPStatus.NO_CONTENT

    response = await client.get(f'/sales/{sale_id}')
    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_delete_sale_not_found(client):
    response = await client.delete('/sales/9999')
    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_filter_by_category(client):
    await client.post(
        '/sales',
        json={
            'product_name': 'Coca-Cola',
            'category': 'Bebidas',
            'quantity': 10,
            'unit_price': 7.00,
            'sale_date': '2026-02-01T10:00:00Z',
        },
    )
    await client.post(
        '/sales',
        json={
            'product_name': 'Notebook',
            'category': 'Eletronicos',
            'quantity': 1,
            'unit_price': 3000.00,
            'sale_date': '2026-02-01T10:00:00Z',
        },
    )

    response = await client.get('/sales?category=Bebidas')
    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert all(s['category'] == 'Bebidas' for s in data)


async def test_filter_by_period(client):
    await client.post(
        '/sales',
        json={
            'product_name': 'Item Janeiro',
            'category': 'Geral',
            'quantity': 1,
            'unit_price': 100.00,
            'sale_date': '2026-01-15T10:00:00Z',
        },
    )
    await client.post(
        '/sales',
        json={
            'product_name': 'Item Marco',
            'category': 'Geral',
            'quantity': 1,
            'unit_price': 200.00,
            'sale_date': '2026-03-15T10:00:00Z',
        },
    )

    response = await client.get(
        '/sales?start=2026-01-01T00:00:00Z'
        '&end=2026-01-31T23:59:59Z'
    )
    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert len(data) == 1
    assert data[0]['product_name'] == 'Item Janeiro'


async def test_create_sale_invalid_data(client):
    response = await client.post(
        '/sales',
        json={
            'product_name': '',
            'category': 'Test',
            'quantity': 1,
            'unit_price': 10.00,
            'sale_date': '2026-01-01T10:00:00Z',
        },
    )
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


async def test_analytics_total_revenue(client):
    await client.post(
        '/sales',
        json={
            'product_name': 'Item A',
            'category': 'Geral',
            'quantity': 10,
            'unit_price': 100.00,
            'sale_date': '2026-01-01T10:00:00Z',
        },
    )

    response = await client.get('/sales/analytics/total-revenue')
    assert response.status_code == HTTPStatus.OK
    assert response.json() >= 1000.0


async def test_analytics_empty(client):
    response = await client.get('/sales/analytics/total-revenue')
    assert response.status_code == HTTPStatus.OK
    assert response.json() == 0.0


async def test_analytics_with_period_filter(client):
    await client.post(
        '/sales',
        json={
            'product_name': 'Jan Sale',
            'category': 'Geral',
            'quantity': 5,
            'unit_price': 200.00,
            'sale_date': '2026-01-15T10:00:00Z',
        },
    )
    await client.post(
        '/sales',
        json={
            'product_name': 'Mar Sale',
            'category': 'Geral',
            'quantity': 3,
            'unit_price': 100.00,
            'sale_date': '2026-03-15T10:00:00Z',
        },
    )

    response = await client.get(
        '/sales/analytics/total-revenue'
        '?start=2026-01-01T00:00:00Z'
        '&end=2026-01-31T23:59:59Z'
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == 1000.0


async def test_analytics_with_category_filter(client):
    await client.post(
        '/sales',
        json={
            'product_name': 'Agua',
            'category': 'Bebidas',
            'quantity': 20,
            'unit_price': 3.00,
            'sale_date': '2026-01-01T10:00:00Z',
        },
    )
    await client.post(
        '/sales',
        json={
            'product_name': 'PC',
            'category': 'Eletronicos',
            'quantity': 1,
            'unit_price': 5000.00,
            'sale_date': '2026-01-01T10:00:00Z',
        },
    )

    response = await client.get(
        '/sales/analytics/total-revenue?category=Bebidas'
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == 60.0


async def test_create_text(client, mock_mongo):
    response = await client.post(
        '/sales/text/1?text=Otimo+produto'
    )
    assert response.status_code == HTTPStatus.OK
    mock_mongo.insert_one.assert_called_once_with(
        {'sale_id': 1, 'text': 'Otimo produto'}
    )


async def test_get_texts(client, mock_mongo):
    mock_mongo.find.return_value = AsyncIterator(
        [
            {'sale_id': 1, 'text': 'Texto A'},
            {'sale_id': 1, 'text': 'Texto B'},
        ]
    )

    response = await client.get('/sales/1/texts')
    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert len(data) == 2
    assert data[0]['text'] == 'Texto A'


async def test_search_texts(client, mock_mongo):
    mock_mongo.find.return_value = AsyncIterator(
        [{'sale_id': 1, 'text': 'Cliente elogiou'}]
    )

    response = await client.get(
        '/sales/texts/search?q=elogiou'
    )
    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert len(data) == 1
    assert 'elogiou' in data[0]['text']


async def test_search_sales_by_text(client, mock_mongo):
    create = await client.post(
        '/sales',
        json={
            'product_name': 'Produto Buscado',
            'category': 'Geral',
            'quantity': 1,
            'unit_price': 50.00,
            'sale_date': '2026-01-01T10:00:00Z',
        },
    )
    sale_id = create.json()['id']

    mock_mongo.find.return_value = AsyncIterator(
        [{'sale_id': sale_id}]
    )

    response = await client.get(
        '/sales/texts/search/sales?q=buscado'
    )
    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert len(data) == 1
    assert data[0]['product_name'] == 'Produto Buscado'


async def test_search_sales_by_text_no_results(
    client, mock_mongo
):
    mock_mongo.find.return_value = AsyncIterator([])

    response = await client.get(
        '/sales/texts/search/sales?q=inexistente'
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


class AsyncIterator:
    """Helper to mock MongoDB async cursor."""

    def __init__(self, items):
        self.items = iter(items)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return next(self.items)
        except StopIteration:
            raise StopAsyncIteration
