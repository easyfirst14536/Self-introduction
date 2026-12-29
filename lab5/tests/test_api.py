import pytest, requests
BASE="http://127.0.0.1:5050"
@pytest.fixture(autouse=True)
def reset():
    assert requests.post(BASE+"/api/_reset", timeout=5).status_code == 200
def get(path): return requests.get(BASE+path,timeout=5)
def order(data): return requests.post(BASE+"/api/orders",json=data,timeout=5)
def test_list():
    r=get("/api/products"); assert r.status_code==200
    b=r.json(); assert isinstance(b["total"],int) and b["total"]==len(b["items"])
    for p in b["items"]:
        assert isinstance(p["id"],int) and isinstance(p["name"],str)
        assert isinstance(p["price"],(int,float)) and isinstance(p["stock"],int)
        assert p["status"] in ("on","off")
@pytest.mark.parametrize("status",["on","off"])
def test_filter(status):
    r=get("/api/products?status="+status); assert r.status_code==200
    assert all(p["status"]==status for p in r.json()["items"])
def test_invalid_status():
    r=get("/api/products?status=bad"); assert r.status_code==400 and r.json()["code"]=="E_PARAM"
def test_detail_missing():
    r=get("/api/products/999"); assert r.status_code==404 and r.json()["code"]=="E_NOT_FOUND"
def test_detail():
    r=get("/api/products/1"); assert r.status_code==200 and r.json()["id"]==1
def test_order_and_retrieve():
    product=get("/api/products/1").json(); r=order({"product_id":1,"quantity":1}); assert r.status_code==200
    o=r.json(); assert isinstance(o["order_id"],int); assert o["product_id"]==1 and o["quantity"]==1
    assert o["state"]=="created" and o["amount"]==product["price"]
    assert get("/api/orders/"+str(o["order_id"])).json()==o
@pytest.mark.parametrize("quantity",[0,100,-1,1.5,"1"])
def test_invalid_quantity(quantity):
    r=order({"product_id":1,"quantity":quantity}); assert r.status_code==400 and r.json()["code"]=="E_PARAM"
def test_missing_field():
    r=order({"product_id":1}); assert r.status_code==400 and r.json()["code"]=="E_PARAM"
def test_missing_product():
    r=order({"product_id":999,"quantity":1}); assert r.status_code==404 and r.json()["code"]=="E_NOT_FOUND"
def test_off_shelf():
    r=order({"product_id":3,"quantity":1}); assert r.status_code==409 and r.json()["code"]=="E_OFF_SHELF"
def test_no_stock():
    r=order({"product_id":2,"quantity":1}); assert r.status_code==409 and r.json()["code"]=="E_NO_STOCK"
def test_order_not_found():
    r=get("/api/orders/999"); assert r.status_code==404 and r.json()["code"]=="E_NOT_FOUND"
def test_half_up_amount():
    from decimal import Decimal, ROUND_HALF_UP
    price=Decimal(str(get("/api/products/4").json()["price"]))
    expected=float(price.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP))
    r=order({"product_id":4,"quantity":1}); assert r.status_code==200
    assert r.json()["amount"]==expected
