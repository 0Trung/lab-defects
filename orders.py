"""orders.py - Xử lý đơn hàng cho một cửa hàng nhỏ (mã xuất phát cho bài thực hành)."""
import json

RATES = {"SAVE10": 0.1, "SAVE20": 0.2}
FIXED_DISCOUNTS = {"FIXED50": 50}
TAX_RATE = 0.1
SHIPPING_FEE = 30
FREE_SHIPPING_THRESHOLD = 500


class Order:
    def __init__(self, id, customer, items=None, coupon=None):
        self.id = id
        self.customer = customer
        self.items = items if items is not None else []
        self.coupon = coupon
        self.status = "new"


def add_item(order, name, price, qty=1):
    order.items.append({"name": name, "price": price, "qty": qty})


def line_total(item):
    return item["price"] * item["qty"]


def subtotal(order):
    return sum(line_total(item) for item in order.items)


def apply_coupon(amount, coupon):
    if coupon in FIXED_DISCOUNTS:
        return max(0, amount - FIXED_DISCOUNTS[coupon])
    return amount - amount * RATES.get(coupon, 0)


def shipping_fee(amount):
    if amount >= FREE_SHIPPING_THRESHOLD:
        return 0
    return SHIPPING_FEE


def calc_total(order):
    discounted = apply_coupon(subtotal(order), order.coupon)
    tax = discounted * TAX_RATE
    return round(discounted + tax + shipping_fee(discounted), 2)


def cancel_order(order):
    if order.status in ("new", "paid"):
        order.status = "cancelled"
        return True
    return False


def find_orders_by_customer(orders, name):
    return [order for order in orders if name.lower() == order.customer.lower()]


def paginate(items, page, size):
    if page < 1 or size < 1:
        raise ValueError("page và size phải >= 1")
    start = (page - 1) * size
    return items[start:start + size]


def average_order_value(orders):
    if not orders:
        return 0
    return round(sum(calc_total(order) for order in orders) / len(orders), 2)


def total_revenue(orders):
    return round(sum(calc_total(order) for order in orders if order.status != "cancelled"), 2)


def load_orders(path):
    with open(path, encoding="utf-8") as file:
        records = json.load(file)
    result = []
    for record in records:
        result.append(Order(record["id"], record["customer"], record.get("items", []), record.get("coupon")))
    return result


def invoice_text(order):
    lines = [f"Đơn hàng #{order.id}", f"Khách: {order.customer}"]
    for item in order.items:
        lines.append(f"{item['name']} x{item['qty']} = {line_total(item)}")
    if order.coupon:
        lines.append(f"Mã giảm giá: {order.coupon}")
    lines.append(f"Tổng: {calc_total(order)}")
    return "\n".join(lines)