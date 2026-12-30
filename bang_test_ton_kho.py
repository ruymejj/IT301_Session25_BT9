"""Bảng test cho hàm lọc hàng sắp hết trên KiotViet, và công cụ đánh giá một bảng test."""

GROUPS = ["rỗng", "một phần tử", "có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]


def low_stock(stock, threshold):
    """Có sẵn. Bản đúng: list mã hàng có tồn nhỏ hơn threshold, theo mã tăng dần; stock là list (mã, tồn)."""
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v1(stock, threshold):
    """Có sẵn. Bản lỗi 1."""
    return sorted(code for code, quantity in stock if quantity <= threshold)


def low_stock_v2(stock, threshold):
    """Có sẵn. Bản lỗi 2."""
    return [code for code, quantity in stock if quantity < threshold]


def low_stock_v3(stock, threshold):
    """Có sẵn. Bản lỗi 3."""
    if min(quantity for code, quantity in stock) >= threshold:
        return []
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v4(stock, threshold):
    """Có sẵn. Bản lỗi 4."""
    return sorted(code for code, quantity in stock if 0 < quantity < threshold)


BUGGY = [low_stock_v1, low_stock_v2, low_stock_v3, low_stock_v4]
WEAK = [(([("SP01", 2), ("SP02", 9)], 5), ["SP01"]), (([("SP01", 1), ("SP02", 3), ("SP03", 8)], 4), ["SP01", "SP02"])]

CASES = [  # Viết bảng test của bạn vào đây: mỗi dòng là ((stock, threshold), expected)
    # Dòng 1 - nhóm: rỗng. Bắt bản lỗi 3 (min() của dãy rỗng báo ValueError).
    (([], 5), []),
    # Dòng 2 - nhóm: một phần tử, không tồn tại. Giữ chỗ cho hai nhóm biên, không nhắm bản lỗi nào.
    (([("SP01", 9)], 5), []),
    # Dòng 3 - nhóm: có trùng, đã xếp, không tồn tại. Bắt bản lỗi 1 (tồn đúng bằng ngưỡng).
    (([("SP01", 5), ("SP02", 5)], 5), []),
    # Dòng 4 - nhóm: đảo ngược. Bắt bản lỗi 2 (không xếp mã) và bản lỗi 4 (bỏ sót tồn 0).
    (([("SP03", 2), ("SP02", 0), ("SP01", 9)], 5), ["SP02", "SP03"]),
    # Dòng 5 - nhóm: có trùng (mã không theo thứ tự). Cũng bắt được bản lỗi 2.
    (([("SP02", 3), ("SP03", 7), ("SP01", 3)], 5), ["SP01", "SP02"]),
]


def groups_of(case):
    """Các nhóm biên mà một dòng ((stock, threshold), expected) thuộc về, theo thứ tự của GROUPS."""
    (stock, _threshold), expected = case
    codes = [code for code, _quantity in stock]
    quantities = [quantity for _code, quantity in stock]
    is_ordered = len(codes) >= 2 and (codes == sorted(codes) or codes == sorted(codes, reverse=True))
    # Các điều kiện được liệt kê đúng theo thứ tự của GROUPS.
    checks = [
        len(stock) == 0,
        len(stock) == 1,
        len(set(quantities)) < len(quantities),
        is_ordered,
        len(stock) > 0 and not expected,
    ]
    return [group for group, matched in zip(GROUPS, checks) if matched]


def missing_groups(cases):
    """Các nhóm biên chưa có dòng nào trong bảng, theo thứ tự của GROUPS."""
    covered_groups = {group for case in cases for group in groups_of(case)}
    return [group for group in GROUPS if group not in covered_groups]


def first_kill(cases, func):
    """Số thứ tự (từ 1) của dòng đầu tiên làm func trả khác kết quả mong đợi hoặc báo lỗi; không có thì None."""
    for row_number, ((stock, threshold), expected) in enumerate(cases, 1):
        try:
            # Đưa bản sao để hàm đang thử không làm hỏng bảng test.
            actual = func(list(stock), threshold)
        except Exception:
            return row_number
        if actual != expected:
            return row_number
    return None


def table_report(cases, reference, buggy):
    """Các dòng đánh giá bảng test: bản đúng, nhóm còn thiếu, từng bản lỗi bị bắt ở dòng nào."""
    wrong_row = first_kill(cases, reference)
    reference_status = "đạt cả" if wrong_row is None else f"sai ở dòng {wrong_row}"
    missing = ", ".join(missing_groups(cases)) or "không"
    lines = [f"{len(cases)} dòng, bản đúng: {reference_status}", f"nhóm còn thiếu: {missing}"]
    for bug_number, func in enumerate(buggy, 1):
        killed_row = first_kill(cases, func)
        bug_status = "LỌT" if killed_row is None else f"bị bắt ở dòng {killed_row}"
        lines.append(f"bản lỗi {bug_number}: {bug_status}")
    return lines


if __name__ == "__main__":
    print("Bảng của đồng nghiệp:")
    for line in table_report(WEAK, low_stock, BUGGY):
        print(" ", line)
    print("Bảng của bạn:")
    for line in table_report(CASES, low_stock, BUGGY):
        print(" ", line)
