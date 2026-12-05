import builtins
import json
 
from orders import (
    Order,
    add_item,
    average_order_value,
    calc_total,
    cancel_order,
    find_orders_by_customer,
    load_orders,
    paginate,
    invoice_text,
)


def test_calc_total_shipping_boundary_at_500():
    """D1 / R4: sau giảm đúng 500 thì miễn phí vận chuyển: 500 + 50 + 0 = 550.0."""
    order = Order(1, "Ann", [{"name": "A", "price": 500, "qty": 1}], None)
    assert calc_total(order) == 550.0

def test_cancel_order_rejects_cancelled():
    """D2 / R6: đơn đã cancelled không hủy lại được, trả False và giữ nguyên trạng thái."""
    order = Order(1, "Ann", [{"name": "A", "price": 100, "qty": 1}], None)
    order.status = "cancelled"
    assert cancel_order(order) is False
    assert order.status == "cancelled"
 
 
def test_cancel_order_accepts_paid():
    """D2 / R6: đơn paid hủy được, trả True và đổi sang cancelled."""
    order = Order(1, "Ann", [{"name": "A", "price": 100, "qty": 1}], None)
    order.status = "paid"
    assert cancel_order(order) is True
    assert order.status == "cancelled"

def test_paginate_second_and_last_page():
    """D3 / R8: trang bắt đầu từ 1; trang 2 là [3, 4, 5], trang cuối (4) chỉ còn [9]."""
    assert paginate(list(range(10)), 2, 3) == [3, 4, 5]
    assert paginate(list(range(10)), 4, 3) == [9]
 
 
def test_paginate_page_beyond_data():
    """D3 / R8: trang vượt quá dữ liệu trả danh sách rỗng."""
    assert paginate(list(range(10)), 5, 3) == []

def test_calc_total_rounds_to_two_decimals():
    """D4 / R5: 3 x 19.99 = 59.97, thuế 5.997, vận chuyển 30 -> 95.967 làm tròn 95.97."""
    order = Order(1, "Ann", [{"name": "A", "price": 19.99, "qty": 3}], None)
    assert calc_total(order) == 95.97

def test_calc_total_fixed50_not_below_zero():
    """D5 / R2: giá 30 trừ FIXED50 không được âm: 0 + thuế 0 + vận chuyển 30 = 30.0."""
    order = Order(1, "Ann", [{"name": "A", "price": 30, "qty": 1}], "FIXED50")
    assert calc_total(order) == 30.0

def test_calc_total_unknown_coupon_no_discount():
    """D6 / R2: mã không hợp lệ thì không giảm và không lỗi: 100 + 10 + 30 = 140.0."""
    order = Order(1, "Ann", [{"name": "A", "price": 100, "qty": 1}], "BOGUS")
    assert calc_total(order) == 140.0

def test_find_orders_by_customer_exact_name():
    """D7 / R7: tìm 'ann' (không phân biệt hoa thường) chỉ khớp 'Ann', không khớp 'Annabel'."""
    orders = [
        Order(1, "Ann", [{"name": "A", "price": 100, "qty": 1}], None),
        Order(2, "Annabel", [{"name": "A", "price": 100, "qty": 1}], None),
    ]
    assert [order.id for order in find_orders_by_customer(orders, "ann")] == [1]

def test_average_order_value_empty_list():
    """D8 / R9: danh sách rỗng trả 0, không ném ZeroDivisionError."""
    assert average_order_value([]) == 0

def test_order_default_items_not_shared():
    """D9 / R11: thêm hàng vào đơn 1 thì đơn 2 vẫn có danh sách mặt hàng rỗng."""
    first = Order(1, "Ann")
    second = Order(2, "Bob")
    add_item(first, "A", 100)
    assert second.items == []

def test_load_orders_closes_file(tmp_path, monkeypatch):
    """D10 / R12: tệp JSON phải được đóng sau khi đọc; thiếu items thì [], thiếu coupon thì None."""
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([{"id": 1, "customer": "Ann"}]), encoding="utf-8")
    opened = []
    real_open = builtins.open

    def spy_open(*args, **kwargs):
        handle = real_open(*args, **kwargs)
        opened.append(handle)
        return handle

    monkeypatch.setattr(builtins, "open", spy_open)
    orders = load_orders(str(path))
    assert all(handle.closed for handle in opened)
    assert orders[0].items == [] and orders[0].coupon is None

def test_invoice_text_characterization():
    """Characterization: giữ nguyên hành vi hiện tại của invoice_text."""
    order = Order(1, "Ann", [{"name": "Bút", "price": 100, "qty": 2}], "SAVE10")
    assert invoice_text(order) == "Đơn hàng #1\nKhách: Ann\nBút x2 = 200\nMã giảm giá: SAVE10\nTổng: 228.0"