"""Kiểm tra Circle K Cash Book: chạy `python kiem_tra.py`, phải đạt 6/6 mục."""
import os
import subprocess
import sys
import time

import so_quy as sq

HERE = os.path.dirname(os.path.abspath(__file__))


def expect_error(func, message):
    """func() phải ném ValueError với đúng thông báo."""
    try:
        func()
    except ValueError as err:
        assert str(err) == message, f"sai thông báo: {err!r} != {message!r}"
        return
    raise AssertionError(f"không báo lỗi: {message}")


def muc_1_so_du_tung_dong():
    book = sq.make_book()
    assert sq.running_balances(book) == [2450000, 2330000, 3310000, 3010000, 3225000, 3150000]
    assert sq.final_balance(book) == 3150000
    assert sq.format_money(2450000) == "2.450.000đ" and sq.format_money(0) == "0đ"
    assert [tx[0] for tx in sq.recent(book, 2)] == ["GD006", "GD005"]
    assert len(sq.recent(book, 100)) == 6
    assert sq.make_book() is not sq.make_book()  # bản sao, không dùng chung


def muc_2_ghi_giao_dich_va_chi_vuot_quy():
    book = sq.make_book()
    assert sq.add_tx(book, "chi", "500000") == ("GD007", 2650000)
    assert sq.add_tx(book, "Thu", 1000) == ("GD008", 2651000)
    before = [tx[:] for tx in book]
    expect_error(lambda: sq.add_tx(book, "CHI", 2651001),
                 "Không đủ tiền trong quỹ: số dư 2.651.000đ")
    assert book == before, "sổ phải giữ nguyên khi chi vượt quỹ"
    assert sq.add_tx(book, "CHI", 2651000) == ("GD009", 0)  # chi đúng bằng số dư


def muc_3_du_lieu_sai():
    book = sq.make_book()
    expect_error(lambda: sq.add_tx(book, "VAY", 1000), sq.MSG_BAD_TYPE)
    for bad in ["0", "-5", "1.5", "abc", "", "٣"]:
        expect_error(lambda: sq.add_tx(book, "THU", bad), sq.MSG_BAD_AMOUNT)
    for bad in ["0", "-1", "2.5", "x"]:
        expect_error(lambda: sq.recent(book, bad), "Số giao dịch phải là số nguyên dương")
    assert len(book) == 6


def muc_4_bao_cao_top_chi():
    book = sq.make_book()
    assert sq.totals(book) == (1645000, 495000, 3150000)
    book += [["GD007", "CHI", 300000], ["GD008", "CHI", 300000]]
    snapshot = [tx[:] for tx in book]
    assert [tx[0] for tx in sq.top_expenses(book)] == ["GD004", "GD007", "GD008"]
    assert book == snapshot, "top_expenses không được đổi sổ"
    assert sq.top_expenses([["GD001", "THU", 5]]) == []


def muc_5_hieu_nang():
    book = sq.make_big_book(40000)
    start = time.perf_counter()
    balances = sq.running_balances(book)
    assert time.perf_counter() - start < 1, "40.000 giao dịch phải xong trong 1 giây"
    assert balances[-1] == sq.final_balance(book)
    rows = sq.benchmark()
    assert [r[0] for r in rows] == [20000, 40000, 80000]
    assert rows[0][2] < rows[1][2] < rows[2][2]


def muc_6_chay_main():
    keys = [
        "1", "1",            # xem toàn bộ
        "2", "chi", "500000",  # ghi GD007
        "1", "2", "2",       # 2 giao dịch gần nhất
        "1", "2", "0",       # k sai
        "1", "9",            # menu phụ sai
        "2", "vay", "1000",  # loại sai
        "2", "THU", "1.5",   # số tiền sai
        "2", "CHI", "99999999",  # chi vượt quỹ
        "3", "1", "3", "2", "3", "x",
        "abc", "7",          # menu chính sai
        "5",
    ]
    out = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                         input="\n".join(keys) + "\n", capture_output=True,
                         text=True, encoding="utf-8", timeout=30, cwd=HERE).stdout
    for text in [
        "GD001 | THU | 450.000đ | số dư 2.450.000đ",
        "GD006 | CHI | 75.000đ | số dư 3.150.000đ",
        "Đã ghi GD007. Số dư: 2.650.000đ",
        "GD007 | CHI | 500.000đ\nGD006 | CHI | 75.000đ",
        "Lỗi: Số giao dịch phải là số nguyên dương",
        "Lựa chọn không hợp lệ.",
        f"Lỗi: {sq.MSG_BAD_TYPE}",
        f"Lỗi: {sq.MSG_BAD_AMOUNT}",
        "Lỗi: Không đủ tiền trong quỹ: số dư 2.650.000đ",
        "Tổng thu: 1.645.000đ", "Tổng chi: 995.000đ", "Số dư: 2.650.000đ",
        "GD007 | CHI | 500.000đ\nGD004 | CHI | 300.000đ\nGD002 | CHI | 120.000đ",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Chốt ca với số dư 2.650.000đ. Tạm biệt!",
    ]:
        assert text in out, f"thiếu trong output: {text!r}"
    assert "Traceback" not in out


TESTS = [muc_1_so_du_tung_dong, muc_2_ghi_giao_dich_va_chi_vuot_quy, muc_3_du_lieu_sai,
         muc_4_bao_cao_top_chi, muc_5_hieu_nang, muc_6_chay_main]

if __name__ == "__main__":
    passed = 0
    for i, test in enumerate(TESTS, 1):
        try:
            test()
            print(f"[ĐẠT] Mục {i}: {test.__name__}")
            passed += 1
        except Exception as err:  # in lỗi rồi chạy tiếp các mục khác
            print(f"[TRƯỢT] Mục {i}: {test.__name__} -> {err}")
    print(f"Kết quả: {passed}/{len(TESTS)} mục đạt")
    sys.exit(0 if passed == len(TESTS) else 1)
