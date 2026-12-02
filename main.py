"""Circle K Lê Lợi - chương trình menu sổ quỹ trong ca."""
import so_quy

MAIN_MENU = """===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====
1. Xem sổ quỹ
2. Ghi giao dịch
3. Báo cáo
4. Đo hiệu năng
5. Thoát"""

fm = so_quy.format_money


def view_book(book):
    """Chức năng 1: menu phụ xem sổ."""
    print("1. Toàn bộ kèm số dư  2. k giao dịch gần nhất")
    choice = input("Chọn cách xem: ").strip()
    if choice == "1":
        for tx, balance in zip(book, so_quy.running_balances(book)):
            print(f"{tx[0]} | {tx[1]} | {fm(tx[2])} | số dư {fm(balance)}")
    elif choice == "2":
        for tx in so_quy.recent(book, input("Số giao dịch: ")):
            print(f"{tx[0]} | {tx[1]} | {fm(tx[2])}")
    else:
        print("Lựa chọn không hợp lệ.")


def record_tx(book):
    """Chức năng 2: ghi giao dịch."""
    kind = input("Loại (THU/CHI): ")
    amount = input("Số tiền (đồng): ")
    code, balance = so_quy.add_tx(book, kind, amount)
    print(f"Đã ghi {code}. Số dư: {fm(balance)}")


def report(book):
    """Chức năng 3: menu phụ báo cáo."""
    print("1. Tổng thu chi  2. Top 3 khoản chi lớn nhất")
    choice = input("Chọn báo cáo: ").strip()
    if choice == "1":
        total_in, total_out, balance = so_quy.totals(book)
        print(f"Tổng thu: {fm(total_in)}")
        print(f"Tổng chi: {fm(total_out)}")
        print(f"Số dư: {fm(balance)}")
    elif choice == "2":
        top = so_quy.top_expenses(book)
        if not top:
            print("Chưa có khoản chi nào.")
        for tx in top:
            print(f"{tx[0]} | {tx[1]} | {fm(tx[2])}")
    else:
        print("Lựa chọn không hợp lệ.")


def show_benchmark():
    """Chức năng 4: bảng đo hiệu năng, kèm tỉ lệ so với dòng trước."""
    print("n | tính số dư (ms) | getsizeof list sổ (byte)")
    prev_ms = None
    for n, ms, size in so_quy.benchmark():
        ratio = f" (x{ms / prev_ms:.1f})" if prev_ms else ""
        print(f"{n} | {ms:.2f}{ratio} | {size}")
        prev_ms = ms


def main():
    book = so_quy.make_book()
    actions = {"1": view_book, "2": record_tx, "3": report}
    while True:
        print(MAIN_MENU)
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                break
            if choice in actions:
                actions[choice](book)
            elif choice == "4":
                show_benchmark()
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as err:
            print(f"Lỗi: {err}")
        except EOFError:
            break  # hết dữ liệu nhập (Ctrl+D / pipe) thì chốt ca luôn
        print()
    print(f"Chốt ca với số dư {fm(so_quy.final_balance(book))}. Tạm biệt!")


if __name__ == "__main__":
    main()
