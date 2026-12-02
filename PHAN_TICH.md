# Phân tích và thiết kế: Circle K Cash Book CLI

## 1. Dữ liệu và cấu trúc

- Sổ quỹ là `list` các giao dịch `[mã, loại, số tiền]`, xếp theo thời gian; `OPENING = 2000000`.
- `so_quy.py`: chỉ chứa hàm nghiệp vụ (không `input()`/`print()`). Lỗi được báo bằng `ValueError(<thông báo>)`.
- `main.py`: menu, đọc phím, in kết quả, bắt `ValueError` rồi in `Lỗi: <thông báo>`, nên chương trình không bao giờ dừng vì lỗi.
- Tiền được in bằng `format_money`: `2450000 -> 2.450.000đ`.

## 2. Input / Output từng chức năng

| Chức năng | Input | Output thường | Bẫy và output |
|---|---|---|---|
| 1.1 Toàn bộ | sổ | Mỗi dòng `GD001 \| THU \| 450.000đ \| số dư 2.450.000đ` (`running_balances`, 1 lượt) | Bẫy 3: 40.000 dòng xong dưới 1 giây (đo được ~2 ms) |
| 1.2 k gần nhất | `k` (chuỗi) | k dòng `mã \| loại \| tiền`, mới nhất trước; k > số giao dịch thì in hết | k = `0`, `-1`, `2.5`, chữ: `Lỗi: Số giao dịch phải là số nguyên dương` |
| 1.x menu phụ sai | phím khác 1/2 | | `Lựa chọn không hợp lệ.` |
| 2 Ghi giao dịch | loại (gõ thường được), số tiền | `Đã ghi GD007. Số dư: 2.650.000đ` (mã = `GD` + số thứ tự kế tiếp, 3 chữ số) | Loại sai: `Lỗi: Loại giao dịch phải là THU hoặc CHI`. Số tiền `0`, `-5`, `1.5`, chữ: `Lỗi: Số tiền phải là số nguyên dương`. Bẫy 1, chi > số dư: `Lỗi: Không đủ tiền trong quỹ: số dư <tiền>`, sổ giữ nguyên. Chi đúng bằng số dư thì được ghi, số dư về `0đ` |
| 3.1 Tổng | sổ | `Tổng thu: …`, `Tổng chi: …`, `Số dư: …` | |
| 3.2 Top 3 chi | sổ | 3 dòng `mã \| CHI \| tiền`, lớn nhất trước | Bẫy 4: các khoản bằng nhau giữ thứ tự trong sổ (`sorted` ổn định, kể cả khi `reverse=True`), sổ không bị đổi (tạo list mới). Không có khoản chi nào: `Chưa có khoản chi nào.` |
| 3.x menu phụ sai | | | `Lựa chọn không hợp lệ.` |
| 4 Đo hiệu năng | | Bảng `n \| ms \| byte`, kèm tỉ lệ `(xN)` so với dòng trước | |
| 5 Thoát | | `Chốt ca với số dư <tiền>. Tạm biệt!` | Hết input (Ctrl+D) cũng chốt ca như vậy |
| Menu chính sai | | | Bẫy 5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 3. Luồng chương trình

```
book = make_book()
lặp mãi:
    in menu chính; choice = input
    nếu choice == "5": thoát vòng lặp
    thử:
        "1": in menu phụ; "1" -> in sổ kèm running_balances (1 lượt)
                         "2" -> recent(book, k) -> in
                         khác -> "Lựa chọn không hợp lệ."
        "2": add_tx(book, loại, tiền) -> in "Đã ghi ..."
        "3": in menu phụ; "1" -> totals; "2" -> top_expenses hoặc "Chưa có khoản chi nào."
        "4": benchmark() -> in bảng
        khác: "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    bắt ValueError e: in "Lỗi: " + e
    bắt EOFError: thoát vòng lặp
in "Chốt ca với số dư ... Tạm biệt!"
```

`add_tx`: chuẩn hoá loại (`strip().upper()`) và kiểm tra, rồi kiểm tra số tiền (chỉ chữ số ASCII, > 0), tính số dư hiện tại, kiểm tra chi vượt quỹ, cuối cùng mới `append`. Mọi kiểm tra đều chạy trước khi ghi, nên khi lỗi thì sổ không đổi.

## 4. So sánh hai cách tính số dư từng dòng

| | Cộng lại từ đầu cho mỗi dòng | Một lượt duyệt |
|---|---|---|
| Ý tưởng | dòng i: `OPENING + tổng(giao dịch 1..i)` | `số_dư += giao dịch i`, nhớ số dư chạy |
| Số phép cộng | 1 + 2 + … + n = n(n+1)/2 | n |
| Big-O | O(n²) | O(n) |
| n = 40.000 | 800.020.000 phép cộng | 40.000 phép cộng |
| Thời gian ước tính (máy này) | đo được 61 ms (n = 2.000) và 246 ms (n = 4.000), tăng ~x4 khi n gấp đôi. Với n = 40.000 (gấp 10 lần): 246 ms × 100 ≈ **25 giây**, nên màn hình đứng hình | ~1,2 ms cho số dư cuối, ~2 ms khi tạo cả list số dư |

## 5. Số đo chức năng 4 (máy này: macOS, Python 3.14)

```
n | tính số dư (ms) | getsizeof list sổ (byte)
20000 | 0.64 | 173016
40000 | 1.24 (x1.9) | 351064
80000 | 2.43 (x2.0) | 711960
```

- **Thời gian** tăng khoảng **x2** khi n gấp đôi, đúng với O(n). Số đo dao động chút ít giữa các lần chạy, nên `benchmark` lấy min của 5 lần `timeit`.
- **`getsizeof`** cũng tăng khoảng **x2** (173.016, 351.064, 711.960, tức x2,03 rồi x2,03). Nó hơi lớn hơn 8 byte × n vì list cấp dư chỗ khi `append`.
- **`getsizeof` không tính các list con.** Nó chỉ đo chính đối tượng list ngoài: phần đầu list cộng mảng con trỏ (8 byte mỗi phần tử). Mỗi giao dịch `[mã, loại, tiền]` là một list riêng (~80 byte), cộng chuỗi mã (~46 byte) và số nguyên (~28 byte), những phần này đều không được đếm. Muốn biết bộ nhớ thật phải cộng đệ quy `getsizeof` của từng phần tử, hoặc dùng `tracemalloc`.
