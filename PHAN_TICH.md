# Phân tích và thiết kế: bảng test cho hàm lọc hàng sắp hết

## 1. Input / Output

Một dòng của bảng (`case`) có dạng `((stock, threshold), expected)`, trong đó `stock` là `list[tuple[str, int]]`, `threshold` là `int`, `expected` là `list[str]`.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `groups_of` | `case`: một dòng của bảng | `list[str]` tên các nhóm biên của dòng, theo thứ tự `GROUPS` | Bẫy 1: một dòng thuộc nhiều nhóm thì trả đủ các nhóm; không thuộc nhóm nào thì trả `[]`. Bẫy 5: chỉ xét nhóm, không xét dòng có bắt được lỗi hay không. |
| `missing_groups` | `cases`: list các dòng | `list[str]` các nhóm chưa có dòng nào, theo thứ tự `GROUPS`; đủ nhóm thì `[]` | Bảng rỗng: trả đủ 5 nhóm. Bẫy 1: một dòng có thể phủ nhiều nhóm. Bẫy 5: trả `[]` chưa chứng tỏ bảng đủ mạnh. |
| `first_kill` | `cases`: list các dòng; `func`: hàm nhận `(stock, threshold)` | `int`: số thứ tự (từ 1) của dòng đầu tiên mà `func` trả khác `expected`; không có thì `None` | Bẫy 2: `func` báo lỗi thì trả số thứ tự dòng đó. Bẫy 3: `func` nhận bản sao của `stock` nên bảng không đổi. Bảng rỗng: `None`. |
| `table_report` | `cases`; `reference`: hàm đúng; `buggy`: list các hàm lỗi | `list[str]`: dòng về bản đúng, dòng về nhóm còn thiếu, rồi mỗi bản lỗi một dòng (`bị bắt ở dòng k` hoặc `LỌT`) | Bẫy 4: `expected` ghi sai thì dòng đầu là `..., bản đúng: sai ở dòng k`, bảng này không dùng được. Bẫy 2: bản lỗi báo lỗi được tính là bị bắt. |

## 2. Bốn bản lỗi

Số dòng lệnh tính theo tệp `bang_test_ton_kho.py`.

| Bản lỗi | Dòng lệnh sai | Nhóm biên | Dữ liệu nhỏ nhất làm lộ lỗi | Kết quả sai / kết quả đúng |
|---|---|---|---|---|
| 1 | Dòng 13: `quantity <= threshold` (phải là `<`) | Giá trị nằm đúng trên ngưỡng. Đây không phải một trong năm nhóm; dữ liệu bên cạnh thuộc "một phần tử" và "không tồn tại". | `[("SP01", 5)]`, ngưỡng 5 | `["SP01"]` / `[]` |
| 2 | Dòng 18: `return [code for ...]` (thiếu `sorted`) | Đã xếp hoặc đảo ngược (mã đảo ngược) | `[("SP02", 1), ("SP01", 1)]`, ngưỡng 5 | `["SP02", "SP01"]` / `["SP01", "SP02"]` |
| 3 | Dòng 23: `if min(...) >= threshold` (`min` của dãy rỗng) | Rỗng | `[]`, ngưỡng 5 | báo `ValueError` / `[]` |
| 4 | Dòng 30: `0 < quantity < threshold` (loại mất hàng tồn 0) | Giá trị biên 0 (hết hàng). Đây không phải một trong năm nhóm; dữ liệu bên cạnh thuộc "một phần tử". | `[("SP01", 0)]`, ngưỡng 1 | `[]` / `["SP01"]` |

Nhận xét: đi đủ năm nhóm biên vẫn chưa bảo đảm bắt được bản lỗi 1 và 4. Cần thêm hai giá trị biên: tồn bằng ngưỡng và tồn bằng 0.

## 3. Thiết kế bảng CASES

| Dòng | stock, threshold | Kết quả mong đợi (tính tay) | Nhóm biên | Bắt bản lỗi |
|---|---|---|---|---|
| 1 | `[]`, 5 | `[]` (không có hàng nào) | rỗng | 3 |
| 2 | `[("SP01", 9)]`, 5 | `[]` (9 không nhỏ hơn 5) | một phần tử, không tồn tại | không có (giữ chỗ cho nhóm biên) |
| 3 | `[("SP01", 5), ("SP02", 5)]`, 5 | `[]` (5 không nhỏ hơn 5) | có trùng, đã xếp hoặc đảo ngược, không tồn tại | 1 |
| 4 | `[("SP03", 2), ("SP02", 0), ("SP01", 9)]`, 5 | `["SP02", "SP03"]` (2 và 0 nhỏ hơn 5, xếp theo mã) | đã xếp hoặc đảo ngược | 2, 4 |
| 5 | `[("SP02", 3), ("SP03", 7), ("SP01", 3)]`, 5 | `["SP01", "SP02"]` (hai mã tồn 3, xếp theo mã) | có trùng | 2 |

Cột "Bắt bản lỗi" ghi mọi bản lỗi mà dòng đó bắt được khi chạy riêng. Báo cáo chỉ ghi dòng đầu tiên, nên bản lỗi 2 hiện ở dòng 4.

## 4. Giải thuật first_kill và lưu đồ

- **B1.** Nhận `cases` và `func`.
- **B2.** Duyệt lần lượt từng dòng, đánh số `k` từ 1. Hết dòng thì sang B6.
- **B3.** Tạo bản sao của `stock`, gọi `func(bản sao, threshold)` trong khối `try`.
- **B4.** Nếu `func` báo lỗi thì trả về `k` và dừng.
- **B5.** Nếu kết quả khác `expected` thì trả về `k` và dừng; nếu bằng thì quay lại B2.
- **B6.** Trả về `None`.

```mermaid
flowchart TD
    A([Bắt đầu: cases, func]) --> B{Còn dòng chưa xét?}
    B -- Không --> N([Trả về None])
    B -- Có --> C["Lấy dòng thứ k: stock, threshold, expected"]
    C --> D["Gọi func(bản sao của stock, threshold)"]
    D --> E{func báo lỗi?}
    E -- Có --> K([Trả về k])
    E -- Không --> F{kết quả khác expected?}
    F -- Có --> K
    F -- Không --> B
```
