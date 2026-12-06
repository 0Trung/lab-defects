# Báo cáo nhóm 8: tìm lỗi, sửa lỗi và tái cấu trúc

Thành viên và vai trò: Nguyễn Mạnh Trung (Người kiểm thử), Lê Minh Quân (Người rà soát, kiêm ghi chép), Nguyễn Sơn Quân (Người lập trình)

## 1. Nhật ký lỗi

| ID | Hàm | Triệu chứng và cách tái hiện | Nguyên nhân gốc | Loại | Mức độ | Phát hiện bằng | Trạng thái | Commit sửa |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | calc_total | Đơn đúng 500 vẫn bị thu phí vận chuyển 30, ra 580 thay vì 550 (R4). Tái hiện: `test_calc_total_shipping_boundary_at_500` | Điều kiện `t > 500` không gồm giá trị biên | Giá trị biên | Cao | Test nền | Đã sửa | 3eb38d1 |
| D2 | cancel_order | Đơn `shipped` hoặc `cancelled` vẫn hủy được, trả True (R6). Tái hiện: `test_cancel_order_rejects_cancelled` | Chỉ chặn `delivered`; đề chỉ cho hủy `new` và `paid` | Luật nghiệp vụ | Cao | Test nền | Đã sửa | d3b62f6 |
| D3 | paginate | `paginate(range(10), 2, 3)` ra `[6,7,8]` thay vì `[3,4,5]` (R8). Tái hiện: `test_paginate_second_and_last_page` | `page * size` thay vì `(page - 1) * size` | Lệch chỉ số | Trung bình | Test nền | Đã sửa | 24c9d13 |
| D4 | calc_total | 3 x 19.99 ra 95.967 thay vì 95.97 (R5). Tái hiện: `test_calc_total_rounds_to_two_decimals` | Không làm tròn ở bước cuối | Số học | Cao | Rà soát mã | Đã sửa | dbbaec3 |
| D5 | calc_total | Giá 30 với FIXED50 ra 8.0 thay vì 30.0 (R2). Tái hiện: `test_calc_total_fixed50_not_below_zero` | `t - 50` có thể âm, không chặn ở 0 | Giá trị biên | Cao | Rà soát mã theo checklist | Đã sửa | 560cfa7 |
| D6 | calc_total | Mã lạ `"BOGUS"` ném `KeyError` (R2). Tái hiện: `test_calc_total_unknown_coupon_no_discount` | Dùng `RATES[coupon]` thay vì `RATES.get(coupon, 0)` | Đầu vào không hợp lệ | Cao | Thử nghiệm khám phá | Đã sửa | 9195b4f |
| D7 | find_orders_by_customer | Tìm "ann" khớp cả "Annabel" (R7). Tái hiện: `test_find_orders_by_customer_exact_name` | Dùng `in` (chứa chuỗi) thay vì `==` | So khớp chuỗi | Trung bình | Rà soát mã theo checklist | Đã sửa | 047c828 |
| D8 | average_order_value | Danh sách rỗng ném `ZeroDivisionError` (R9). Tái hiện: `test_average_order_value_empty_list` | Chia cho `len(orders)` khi bằng 0 | Chia cho 0 | Trung bình | Rà soát mã theo checklist | Đã sửa | a944498 |
| D9 | Order.__init__ | Hai đơn dùng chung một danh sách `items` (R11). Tái hiện: `test_order_default_items_not_shared` | Tham số mặc định có thể thay đổi `items=[]` | Trạng thái dùng chung | Cao | Rà soát mã theo checklist | Đã sửa | b0625c4 |
| D10 | load_orders | Tệp JSON mở bằng `open()` nhưng không bao giờ đóng (R12). Tái hiện: `test_load_orders_closes_file` | Không dùng `with open(...)` | Tài nguyên | Thấp | Rà soát mã theo checklist | Đã sửa | 1eb6ec9 |

## 2. Nhật ký tái cấu trúc

| STT | Phép | Nơi áp dụng | Trước | Sau | Commit |
| --- | --- | --- | --- | --- | --- |
| 1 | Xóa mã chết | đầu file, calc_total | `import os`, `import datetime`, chú thích `# old_total` | Đã xóa, pyflakes không còn cảnh báo | 8441d21 |
| 2 | Số ma thuật thành hằng số | calc_total | Số 500, 30, 0.1 viết thẳng | `FREE_SHIPPING_THRESHOLD`, `SHIPPING_FEE`, `TAX_RATE` | 4622f1e |
| 3 | Thay if/else bằng bảng dữ liệu | calc_total | `if o.coupon == "FIXED50"` lồng `else` | Bảng `FIXED_DISCOUNTS` kết hợp `RATES` | 82fcfa6 |
| 4 | Tách hàm | calc_total | Vòng `for` cộng tiền nằm trong hàm | Hàm `subtotal` | cece72d |
| 5 | Tách hàm | calc_total | Khối mã giảm giá nằm trong hàm | Hàm `apply_coupon` | bc77567 |
| 6 | Tách hàm | calc_total | Khối phí vận chuyển nằm trong hàm | Hàm `shipping_fee` | e00bbef |
| 7 | Loại bỏ trùng lặp | subtotal, invoice_text | `price * qty` viết hai nơi | Hàm `line_total` dùng chung | 17eb915 |
| 8 | Dùng `sum()` và list comprehension | subtotal, average_order_value, total_revenue, find_orders_by_customer | Vòng `for` cộng dồn và lọc | Biểu thức `sum(...)` và list comprehension | e059ce6 |
| 9 | Dùng f-string | invoice_text | Nối chuỗi bằng `+` và `str()` | f-string, kết quả chuỗi giữ nguyên | 9dc0c07 |
| 10 | Đổi tên biến | toàn file | Tên một chữ cái như `o`, `i`, `t`, `x` | `order`, `item`, `discounted`, `tax` | bb1fc1a |

## 3. Số liệu trước và sau

(Chỉ số orders.py và calc_total đo tại bước 4.0, sau khi sửa lỗi, trước khi tái cấu trúc. Hãy đo lại trên máy của nhóm và thay số nếu khác.)

| Chỉ số | Trước | Sau |
| --- | --- | --- |
| Số test (xanh / tổng) | 7 / 10 | 23 / 23 |
| Số lỗi tìm được / đã sửa | 0 / 0 | 10 / 10 |
| Số test mới viết | 0 | 12 (cộng 1 characterization test) |
| Số dòng của orders.py | 99 | 94 |
| Số dòng của calc_total | 18 | 4 |
| Số cảnh báo pyflakes | 2 | 0 |
| Số hằng số ma thuật trong calc_total | 5 | 1 |

## 4. Câu hỏi làm rõ

| STT | Hành vi đặc tả chưa nói tới | Đề xuất của nhóm |
| --- | --- | --- |
| 1 | Giá hoặc số lượng âm, hoặc số lượng bằng 0, có hợp lệ không (R1)? Hiện `calc_total` vẫn tính bình thường và có thể ra tổng âm. | Từ chối giá âm và số lượng âm bằng `ValueError`; chấp nhận số lượng bằng 0 như một dòng có thành tiền 0. |
| 2 | Mã giảm giá có phân biệt hoa thường không (R2)? Hiện `"save10"` bị coi là mã không hợp lệ nên không được giảm. | Chuẩn hóa mã về chữ in hoa trước khi tra bảng. |
| 3 | Quy tắc làm tròn khi phần thập phân đúng bằng .5 (R5, R9, R10). Hàm `round` của Python làm tròn về số chẵn gần nhất và bị ảnh hưởng bởi sai số số thực, nên `round(2.675, 2)` ra 2.67. | Dùng `decimal.Decimal` với `ROUND_HALF_UP` cho các phép tính tiền. |
| 4 | Định dạng số ở dòng "Tổng" của hóa đơn (R13). Hiện in `228.0`, chưa rõ có cần luôn đủ 2 chữ số như `228.00` hay không. | In đủ 2 chữ số thập phân; khi đó characterization test của `invoice_text` phải đổi kỳ vọng thành `228.00` sau khi thống nhất với giảng viên. |
| 5 | Tệp JSON thiếu trường `id` hoặc `customer`, tệp không tồn tại hoặc JSON hỏng (R12). Hiện chương trình ném `KeyError` hoặc `FileNotFoundError` không kèm thông báo rõ ràng. | Ném `ValueError` có nội dung nêu rõ đơn nào thiếu trường nào, và để `FileNotFoundError` nổi lên như hiện tại. |
| 6 | Tên khách có khoảng trắng đầu hoặc cuối, ví dụ `"Ann "` (R7). Hiện không khớp với `"Ann"`. | Cắt khoảng trắng hai đầu cả tên trong đơn lẫn tên cần tìm trước khi so sánh. |

## 5. Phản tư (mỗi câu 2 đến 3 câu)

1. **Kỹ thuật nào tìm được nhiều lỗi nhất?** Đọc mã theo checklist tìm được nhiều nhất, 7 trên 10 lỗi (D4 đến D10), còn test nền chỉ bắt được 3 lỗi (D1 đến D3). Lỗi D10 (tệp JSON không đóng) và D9 (danh sách mặc định dùng chung) không kỹ thuật nào khác bắt được: chương trình vẫn trả kết quả đúng, test nền vẫn xanh và pyflakes chỉ báo hai import thừa, không báo hai lỗi này.
2. **Có tình huống nào test nền xanh mà mã vẫn sai?** Có. `test_find_customer_exact_name` xanh dù D7 còn nguyên, vì test chỉ dùng hai tên "Ann" và "Bob" nên không phân biệt được phép `in` với phép `==`. Tương tự `test_average_of_two_orders` xanh dù D8 chưa sửa, vì chưa test danh sách rỗng. Điều này cho thấy bộ test chỉ có giá trị khi có ca biên, ca rỗng và ca không hợp lệ, chứ không phải khi chỉ có nhiều test.
3. **Bản sửa nào suýt gây hồi quy, và test nào phát hiện?** D9 dễ sai nhất, vì phải sửa hai dòng: nếu chỉ đổi `items=[]` thành `items=None` mà quên dòng gán `self.items`, thì `self.items` là `None` và `add_item` báo lỗi, test D9 sẽ đỏ ngay. Với D2, test `test_cancel_order_accepts_paid` (xanh từ đầu) bảo vệ khỏi việc sửa quá tay làm đơn `paid` không hủy được nữa.
4. **Phép tái cấu trúc nào hiệu quả nhất, đo bằng chỉ số nào? Characterization test giúp gì?** Phép tách hàm hiệu quả nhất: `calc_total` giảm từ 18 xuống 4 dòng và mỗi bước nhỏ như tính tổng phụ, áp mã giảm giá, tính phí vận chuyển có tên riêng. Phép dùng hằng số và bảng dữ liệu đưa số hằng số ma thuật trong `calc_total` từ 5 xuống 1. Characterization test cho `invoice_text` giúp đổi sang f-string và đổi tên biến mà biết chắc chuỗi hóa đơn không đổi, vì trước đó hàm này không có test nào bảo vệ.
5. **Nếu có thêm 30 phút, nhóm sẽ làm gì khác?** Nhóm sẽ viết thêm test cho `total_revenue`, `invoice_text` với đơn không mã và đơn rỗng, và `load_orders` với tệp hợp lệ, vì các hàm này chưa có test riêng. Nhóm cũng sẽ đo độ bao phủ bằng `pytest --cov` để biết còn dòng nào chưa được test chạm tới, rồi trao đổi với giảng viên về các câu hỏi làm rõ ở mục 4, đặc biệt là quy tắc làm tròn.

## 6. Kết quả python -m pytest -v lần cuối:

![alt text](image.png)

## 7. Kết quả git log --oneline lần cuối:
```
f85fc19 (HEAD -> main, origin/main, origin/HEAD) doc: Thêm BAO_CAO.md
bb1fc1a refactor: đổi tên biến một chữ cái thành tên có nghĩa
9dc0c07 refactor: viết lại invoice_text bằng f-string
e059ce6 refactor: dùng sum() và list comprehension thay vòng for
17eb915 refactor: gom price * qty thành hàm line_total
e00bbef refactor: tách hàm apply_coupon và shipping_fee khỏi calc_total
bc77567 refactor: tách hàm apply_coupon khỏi calc_total
cece72d refactor: tách hàm subtotal khỏi calc_total
1877c96 chore: bỏ các file tạm
82fcfa6 refactor: thay chuỗi if/else mã giảm giá bằng bảng FIXED_DISCOUNTS
4622f1e refactor: thay số ma thuật bằng hằng số TAX_RATE, SHIPPING_FEE, FREE_SHIPPING_THRESHOLD
8441d21 refactor: xóa import thừa và mã cũ đã đóng thành chú thích
0a026a3 test: characterization test cho invoice_text
1eb6ec9 fix(D10): đóng tệp JSON sau khi đọc
a944498 fix(D8): giá trị trung bình của danh sách rỗng là 0
047c828 fix(D7): so khớp chính xác tên khách hàng
24c9d13 fix(D3): số trang bắt đầu từ 1
b0625c4 fix(D9): mỗi đơn có danh sách mặt hàng riêng
9195b4f fix(D6): mã giảm giá không hợp lệ thì không giảm
560cfa7 fix(D5): FIXED50 không làm số tiền sau giảm âm
dbbaec3 fix(D4): làm tròn tổng thanh toán 2 chữ số
d3b62f6 fix(D2): chỉ hủy được đơn ở trạng thái new hoặc paid
3eb38d1 fix(D1): miễn phí vận chuyển khi đạt đúng 500
9802a60 test(D10): tệp JSON phải được đóng sau khi đọc
75c5868 test(D9): hai đơn không dùng chung danh sách mặt hàng
38c0f30 test(D8): giá trị trung bình của danh sách rỗng
bc741b9 test(D7): tìm khách phải khớp chính xác tên
84f3eb2 test(D6): mã giảm giá lạ không gây lỗi
d9dcc21 test(D5): FIXED50 không làm số tiền âm
cd08535 test(D4): kiểm tra làm tròn 2 chữ số
51d2b01 test(D3): kiểm tra phân trang trang 2 và trang cuối
ccb858a test(D2): đơn đã cancelled không được hủy lại
3fd24cc test(D1): kiểm tra hàm test_calc_total_shipping_boundary_at_500
c0d9d4a chore: mã xuất phát
```