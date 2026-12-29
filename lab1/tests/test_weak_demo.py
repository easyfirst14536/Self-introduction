import pytest
from app.price import apply_discount,calc_tax,final_price
def test_weak():
 for a,r in [(0,0),(100,.3),(.125,0)]: assert apply_discount(a,r) is not None
 for a,r in [(-1,0),(1,-.01),(1,.31)]:
  with pytest.raises(ValueError): apply_discount(a,r)
 for c in ("general","agri","service"): assert calc_tax(100,c) is not None
 with pytest.raises(ValueError): calc_tax(-1,"general")
 with pytest.raises(ValueError): calc_tax(1,"bad")
 for a,m in [(100,False),(100,True),(1,True)]: assert final_price(a,.1,"general",m) is not None
