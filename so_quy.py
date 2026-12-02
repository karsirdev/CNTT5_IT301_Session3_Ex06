"""Circle K Cash Book - các hàm nghiệp vụ sổ quỹ trong ca.

Mỗi giao dịch là list [mã, loại "THU"/"CHI", số tiền (đồng)], xếp theo thời gian.
Các hàm ở đây không gọi input()/print(); lỗi nghiệp vụ được báo bằng ValueError
với thông báo đúng như đề, main.py in ra dạng "Lỗi: <thông báo>".
"""
import random
import sys
import timeit

OPENING = 2000000  # quỹ đầu ca (đồng)

_SAMPLE_BOOK = [
    ["GD001", "THU", 450000],
    ["GD002", "CHI", 120000],
    ["GD003", "THU", 980000],
    ["GD004", "CHI", 300000],
    ["GD005", "THU", 215000],
    ["GD006", "CHI", 75000],
]

MSG_BAD_TYPE = "Loại giao dịch phải là THU hoặc CHI"
MSG_BAD_AMOUNT = "Số tiền phải là số nguyên dương"
MSG_BAD_K = "Số giao dịch phải là số nguyên dương"


# ---------------------------------------------------------------- Có sẵn
def make_book():
    """Có sẵn. Trả về bản sao 6 giao dịch mẫu GD001..GD006."""
    return [tx[:] for tx in _SAMPLE_BOOK]


def make_big_book(n, seed=1):
    """Có sẵn. Sổ giả lập n giao dịch, luôn THU trước nên số dư không âm."""
    rng = random.Random(seed)
    book = []
    for i in range(1, n + 1):
        kind = "THU" if i % 2 else "CHI"
        book.append([f"GD{i:03d}", kind, rng.randint(1, 100) * 1000])
    return book


# ---------------------------------------------------------------- Tiện ích
def format_money(amount):
    """2450000 -> '2.450.000đ' (dấu chấm phân cách hàng nghìn)."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_positive_int(text, message):
    """Đổi text sang số nguyên dương; sai (0, -5, 1.5, chữ) thì ValueError(message)."""
    s = str(text).strip()
    # isascii: chặn chữ số Unicode như '٣' mà isdigit() vẫn chấp nhận
    if not (s.isascii() and s.isdigit()) or int(s) <= 0:
        raise ValueError(message)
    return int(s)


def _signed(tx):
    """Giá trị có dấu của một giao dịch: THU cộng, CHI trừ."""
    return tx[2] if tx[1] == "THU" else -tx[2]


# ---------------------------------------------------------------- Chức năng 1
def running_balances(book, opening=OPENING):
    """Số dư sau từng giao dịch, tính trong MỘT lượt duyệt: O(n)."""
    result = []
    balance = opening
    for tx in book:
        balance += _signed(tx)
        result.append(balance)
    return result


def final_balance(book, opening=OPENING):
    """Số dư cuối sổ, một lượt duyệt."""
    balance = opening
    for tx in book:
        balance += _signed(tx)
    return balance


def recent(book, k):
    """k giao dịch gần nhất, mới nhất trước. k sai -> ValueError(MSG_BAD_K)."""
    k = parse_positive_int(k, MSG_BAD_K)
    return book[-k:][::-1]


# ---------------------------------------------------------------- Chức năng 2
def add_tx(book, kind, amount, opening=OPENING):
    """Ghi một giao dịch vào cuối sổ, trả về (mã mới, số dư sau giao dịch).

    kind: "THU"/"CHI", không phân biệt hoa thường.
    amount: số nguyên dương (int hoặc chuỗi).
    Lỗi (ValueError, sổ giữ nguyên):
      - Loại khác THU/CHI: "Loại giao dịch phải là THU hoặc CHI"
      - Số tiền 0, -5, 1.5, chữ: "Số tiền phải là số nguyên dương"
      - Chi lớn hơn số dư: "Không đủ tiền trong quỹ: số dư <tiền>"
    Chi đúng bằng số dư được phép (số dư về 0).
    """
    kind = str(kind).strip().upper()
    if kind not in ("THU", "CHI"):
        raise ValueError(MSG_BAD_TYPE)
    amount = parse_positive_int(amount, MSG_BAD_AMOUNT)
    balance = final_balance(book, opening)
    if kind == "CHI" and amount > balance:
        raise ValueError(f"Không đủ tiền trong quỹ: số dư {format_money(balance)}")
    code = f"GD{len(book) + 1:03d}"
    book.append([code, kind, amount])
    return code, balance + _signed(book[-1])


# ---------------------------------------------------------------- Chức năng 3
def totals(book, opening=OPENING):
    """(tổng thu, tổng chi, số dư cuối)."""
    total_in = sum(tx[2] for tx in book if tx[1] == "THU")
    total_out = sum(tx[2] for tx in book if tx[1] == "CHI")
    return total_in, total_out, opening + total_in - total_out


def top_expenses(book, k=3):
    """k khoản chi lớn nhất; sorted() ổn định nên bằng nhau giữ thứ tự sổ, sổ không đổi."""
    expenses = [tx for tx in book if tx[1] == "CHI"]
    return sorted(expenses, key=lambda tx: tx[2], reverse=True)[:k]


# ---------------------------------------------------------------- Chức năng 4
def benchmark(sizes=(20000, 40000, 80000), repeat=5):
    """Trả về list (n, ms một lần tính số dư cuối, getsizeof list sổ)."""
    rows = []
    for n in sizes:
        book = make_big_book(n)
        # lấy min của vài lần đo để bớt nhiễu từ hệ điều hành
        seconds = min(timeit.repeat(lambda: final_balance(book), number=1, repeat=repeat))
        rows.append((n, seconds * 1000, sys.getsizeof(book)))
    return rows
