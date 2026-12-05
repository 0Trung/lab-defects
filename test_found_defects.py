from orders import Order, add_item, calc_total 


def test_calc_total_shipping_boundary_at_500():
    """D1 / R4: sau giảm đúng 500 thì miễn phí vận chuyển: 500 + 50 + 0 = 550.0."""
    order = Order(1, "Ann", [{"name": "A", "price": 500, "qty": 1}], None)
    assert calc_total(order) == 550.0