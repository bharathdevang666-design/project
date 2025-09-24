from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI(title='Order Management API (HATEOAS) - Demo')

# In-memory demo data
CUSTOMERS = {
    'cust_1001': {
        'id': 'cust_1001',
        'email': 'alice@example.com',
        'name': 'Alice Lee',
        'created_at': '2025-06-01T09:12:00Z'
    }
}

ORDERS = {
    'ord_2001': {
        'id': 'ord_2001',
        'order_number': '2025-0001',
        'customer_id': 'cust_1001',
        'status': 'SHIPPED',
        'total_amount': 129.95,
        'created_at': '2025-09-10T12:00:00Z'
    }
}

ORDER_ITEMS = {
    'ord_2001': [
        {
            'id': 'item_3001',
            'product_id': 'prod_4001',
            'product_name': 'Wireless Mouse',
            'quantity': 1,
            'unit_price': 29.99
        }
    ]
}

PRODUCTS = {
    'prod_4001': {
        'id': 'prod_4001',
        'sku': 'WM-001',
        'name': 'Wireless Mouse',
        'category_id': 'cat_10',
        'price': 29.99,
        'inventory': 120
    }
}

PAYMENTS = {
    'ord_2001': {
        'id': 'pay_5001',
        'order_id': 'ord_2001',
        'status': 'COMPLETED',
        'amount': 129.95,
        'method': 'CARD',
        'transaction_id': 'txn_98765',
        'paid_at': '2025-09-10T12:01:00Z'
    }
}

@app.get('/v1/customers/{customer_id}')
def get_customer(customer_id: str):
    c = CUSTOMERS.get(customer_id)
    if not c:
        raise HTTPException(status_code=404, detail='Customer not found')
    body = dict(c)
    body['_links'] = {
        'self': {'href': f'/v1/customers/{customer_id}'},
        'orders': {'href': f'/v1/customers/{customer_id}/orders{{?page,limit}}', 'templated': True},
        'update': {'href': f'/v1/customers/{customer_id}', 'method': 'PUT'}
    }
    return JSONResponse(content=body)

@app.get('/v1/customers/{customer_id}/orders')
def list_customer_orders(customer_id: str, page: int = 1, limit: int = 10):
    orders = [o for o in ORDERS.values() if o['customer_id'] == customer_id]
    items = []
    for o in orders:
        items.append({
            'order_id': o['id'],
            'status': o['status'],
            'total_amount': o['total_amount'],
            '_links': {
                'self': {'href': f'/v1/orders/{o["id"]}'},
                'items': {'href': f'/v1/orders/{o["id"]}/items'},
                'payment': {'href': f'/v1/orders/{o["id"]}/payment'}
            }
        })
    return {'customer_id': customer_id, 'page': page, 'limit': limit, 'total': len(items), 'items': items, '_links': {'self': {'href': f'/v1/customers/{customer_id}/orders?page={page}&limit={limit}'}, 'customer': {'href': f'/v1/customers/{customer_id}'}}}

@app.get('/v1/orders/{order_id}')
def get_order(order_id: str):
    o = ORDERS.get(order_id)
    if not o:
        raise HTTPException(status_code=404, detail='Order not found')
    body = {k: o[k] for k in ['id','order_number','customer_id','status','total_amount','created_at'] if k in o}
    body['_links'] = {
        'self': {'href': f'/v1/orders/{order_id}'},
        'customer': {'href': f'/v1/customers/{o["customer_id"]}'},
        'items': {'href': f'/v1/orders/{order_id}/items'},
        'payment': {'href': f'/v1/orders/{order_id}/payment'}
    }
    return JSONResponse(content=body)

@app.get('/v1/orders/{order_id}/items')
def get_order_items(order_id: str):
    items = ORDER_ITEMS.get(order_id, [])
    # create copies to avoid mutating original demo data
    res_items = []
    for it in items:
        copy_it = dict(it)
        copy_it['_links'] = {
            'self': {'href': f'/v1/orders/{order_id}/items/{it["id"]}'},
            'product': {'href': f'/v1/products/{it["product_id"]}'}
        }
        res_items.append(copy_it)
    return {'order_id': order_id, 'items': res_items, '_links': {'order': {'href': f'/v1/orders/{order_id}'}}}

@app.get('/v1/products/{product_id}')
def get_product(product_id: str):
    p = PRODUCTS.get(product_id)
    if not p:
        raise HTTPException(status_code=404, detail='Product not found')
    body = dict(p)
    body['_links'] = {
        'self': {'href': f'/v1/products/{product_id}'},
        'inventory': {'href': f'/v1/products/{product_id}/inventory'}
    }
    return JSONResponse(content=body)

@app.get('/v1/orders/{order_id}/payment')
def get_order_payment(order_id: str):
    pay = PAYMENTS.get(order_id)
    if not pay:
        raise HTTPException(status_code=404, detail='Payment not found')
    body = dict(pay)
    body['_links'] = {
        'self': {'href': f'/v1/payments/{pay["id"]}'},
        'order': {'href': f'/v1/orders/{order_id}'}
    }
    return JSONResponse(content=body)
