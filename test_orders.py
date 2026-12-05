import pytest

from orders import (
    Order,
    average_order_value,
    calc_total,
    cancel_order,
    find_orders_by_customer,
    paginate,
)


def make(items, coupon=None, id=1, customer="Ann"):
    return Order(id, customer, items, coupon)


def test_total_no_coupon():
    o = make([{"name": "Bút", "price": 100, "qty": 2},
              {"name": "Vở", "price": 50, "qty": 1}])
    assert calc_total(o) == 305.0          # 250 + thuế 25 + vận chuyển 30


def test_total_with_save10():
    o = make([{"name": "Sách", "price": 200, "qty": 1}], "SAVE10")
    assert calc_total(o) == 228.0          # 180 + thuế 18 + vận chuyển 30


def test_free_shipping_above_threshold():
    o = make([{"name": "Ba lô", "price": 600, "qty": 1}])
    assert calc_total(o) == 660.0          # 600 + thuế 60 + miễn phí vận chuyển


def test_free_shipping_at_threshold():
    o = make([{"name": "Ghế", "price": 500, "qty": 1}])
    assert calc_total(o) == 550.0          # 500 + thuế 50 + miễn phí vận chuyển


def test_cancel_new_order():
    o = make([])
    assert cancel_order(o) is True
    assert o.status == "cancelled"


def test_cancel_shipped_order_is_rejected():
    o = make([])
    o.status = "shipped"
    assert cancel_order(o) is False
    assert o.status == "shipped"


def test_find_customer_exact_name():
    orders = [make([], customer="Ann", id=1), make([], customer="Bob", id=2)]
    assert [o.id for o in find_orders_by_customer(orders, "Ann")] == [1]


def test_paginate_first_page():
    assert paginate(list(range(10)), 1, 3) == [0, 1, 2]


def test_paginate_rejects_page_zero():
    with pytest.raises(ValueError):
        paginate([1, 2, 3], 0, 2)


def test_average_of_two_orders():
    a = make([{"name": "A", "price": 100, "qty": 1}])    # 100 + 10 + 30 = 140
    b = make([{"name": "B", "price": 200, "qty": 1}])    # 200 + 20 + 30 = 250
    assert average_order_value([a, b]) == 195.0
