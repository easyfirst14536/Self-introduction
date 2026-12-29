import pytest
from app.price import apply_discount, calc_tax, final_price

@pytest.mark.parametrize("amount,rate,expected", [(100,.1,90),(100,0,100),(100,.3,70),(0,0,0),(.125,0,.13)])
def test_discount(amount,rate,expected):
    assert apply_discount(amount,rate)==pytest.approx(expected)

@pytest.mark.parametrize("amount,rate", [(-1,0),(1,-.01),(1,.31)])
def test_invalid_discount(amount,rate):
    with pytest.raises(ValueError): apply_discount(amount,rate)

@pytest.mark.parametrize("category,expected", [("general",13),("agri",9),("service",6)])
def test_tax(category,expected):
    assert calc_tax(100,category)==pytest.approx(expected)

def test_tax_invalid():
    with pytest.raises(ValueError,match="unknown category"): calc_tax(1,"General")
    with pytest.raises(ValueError): calc_tax(-1,"general")

@pytest.mark.parametrize("amount,rate,category,member,expected", [(100,.1,"general",False,101.7),(100,.1,"general",True,96.7),(1,0,"general",True,0)])
def test_final(amount,rate,category,member,expected):
    assert final_price(amount,rate,category,member)==pytest.approx(expected)
