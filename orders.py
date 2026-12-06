"""orders.py - Xử lý đơn hàng cho một cửa hàng nhỏ (mã xuất phát cho bài thực hành)."""
import json
#import os
#import datetime            #xóa import thừa

RATES = {"SAVE10": 0.1, "SAVE20": 0.2}
TAX_RATE = 0.1
SHIPPING_FEE = 30
FREE_SHIPPING_THRESHOLD = 500
FIXED_DISCOUNTS = {"FIXED50": 50}

class Order:
       def __init__(self, id, customer, items=None, coupon=None):
        self.id = id
        self.customer = customer
        self.items = items if items is not None else []
        self.coupon = coupon
        self.status = "new"


def add_item(o, name, price, qty=1):
    o.items.append({"name": name, "price": price, "qty": qty})

def line_total(i):
    return i["price"] * i["qty"]

def subtotal(o):
    t = 0
    for i in o.items:
       t = t + line_total(i)
    return t

def apply_coupon(t, coupon):
    if coupon in FIXED_DISCOUNTS:
        return max(0, t - FIXED_DISCOUNTS[coupon])
    return t - t * RATES.get(coupon, 0)

def shipping_fee(t):
    if t >= FREE_SHIPPING_THRESHOLD:
        return 0
    return SHIPPING_FEE

def calc_total(o):
    t = subtotal(o)
    t = apply_coupon(t, o.coupon)
    x = t * TAX_RATE
    return round(t + x + shipping_fee(t), 2)


def cancel_order(o):
    if o.status in ("new", "paid"):
        o.status = "cancelled"
        return True
    return False


def find_orders_by_customer(lst, name):
    r = []
    for x in lst:
        if name.lower() == x.customer.lower():
            r.append(x)
    return r


def paginate(items, page, size):
    if page < 1 or size < 1:
        raise ValueError("page và size phải >= 1")
    start = (page - 1) * size
    return items[start:start + size]


def average_order_value(orders):
    if not orders:
        return 0
    total = 0
    for o in orders:
        total += calc_total(o)
    return round(total / len(orders), 2)


def total_revenue(orders):
    s = 0
    for o in orders:
        if o.status != "cancelled":
            s += calc_total(o)
    return round(s, 2)


def load_orders(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    result = []
    for d in data:
        result.append(Order(d["id"], d["customer"], d.get("items", []), d.get("coupon")))
    return result


def invoice_text(o):
    lines = []
    lines.append("Đơn hàng #" + str(o.id))
    lines.append("Khách: " + o.customer)
    for i in o.items:
        lines.append(i["name"] + " x" + str(i["qty"]) + " = " + str(line_total(i)))
    if o.coupon:
        lines.append("Mã giảm giá: " + o.coupon)
    lines.append("Tổng: " + str(calc_total(o)))
    return "\n".join(lines)
