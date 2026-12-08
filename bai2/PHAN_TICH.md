# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `record(code, title)` | `code: str` (mã bài), `title: str` (tên bài) | `str`: `"Đã ghi: <MÃ> - <TÊN>"` (khi thêm bài mới và chưa vượt `limit`) | - **Bẫy 1** (thừa khoảng trắng / chữ thường): chuẩn hóa rồi trả về đúng định dạng `"Đã ghi: <MÃ_HOA> - <TÊN_SẠCH>"`.<br>- **Bẫy 2** (nghe lại bài đã có, không ở đầu): `"Đã đưa lên đầu: <MÃ> - <TÊN>"`.<br>- **Bẫy 3** (nghe lại bài đang ở đầu): `"Bài <MÃ> đang ở đầu lịch sử."`.<br>- **Bẫy 4** (thêm bài mới làm vượt `limit`): `"Đã ghi: <MÃ_MỚI> - <TÊN_MỚI> (bỏ bài cũ nhất: <MÃ_CŨ> - <TÊN_CŨ>)"`. |
| `remove_song(code)` | `code: str` (mã bài cần xóa) | `str`: `"Đã xóa khỏi lịch sử: <MÃ> - <TÊN>"` | - **Bẫy 1** (thừa khoảng trắng / chữ thường): chuẩn hóa mã trước khi tìm.<br>- **Bẫy 5** (không tìm thấy): `"Không tìm thấy bài <MÃ> trong lịch sử."`.<br>- **Bẫy 5** (xóa đầu / cuối / node duy nhất): trả về `"Đã xóa khỏi lịch sử: <MÃ> - <TÊN>"` và cập nhật `head`, `tail`, `prev`, `next` đúng quy chuẩn. |
| `to_lines()` | Không có tham số | `list[str]`: danh sách các dòng `"1. <MÃ> - <TÊN>"`, `"2. ..."`, đi từ `head` theo `next` (mới đến cũ) | - Lịch sử rỗng (`head is None`): `["Chưa có lịch sử nghe."]` |
| `to_lines_oldest_first()` | Không có tham số | `list[str]`: danh sách các dòng `"1. <MÃ> - <TÊN>"`, `"2. ..."`, đi từ `tail` theo `prev` (cũ đến mới) | - Lịch sử rỗng (`tail is None`): `["Chưa có lịch sử nghe."]` |

## 2. Giải pháp

### Cách tổ chức mã để không lặp các đoạn sửa liên kết

Tách các thao tác thao tác con trỏ dùng chung thành 4 phương thức phụ (helper methods) trong `RecentHistory`:

1. `_normalize_code(code)`: chuẩn hóa mã bài (`strip().upper()`), dùng chung cho `record` và `remove_song`.
2. `_find_node(normalized_code)`: duyệt từ `head` theo `next` để tìm node theo mã bài, dùng chung cho `record` và `remove_song`.
3. `_unlink_node(node)`: gỡ một node bất kỳ khỏi danh sách liên kết đôi trong $O(1)$ và giảm `size`. Được dùng ở 3 chỗ: gỡ node cũ khi nghe lại trong `record`, gỡ `tail` khi vượt `limit` trong `record`, và gỡ node cần xóa trong `remove_song`.
4. `_prepend_node(node)`: chèn một node rời vào đầu danh sách (`head`) trong $O(1)$ và tăng `size`. Được dùng ở 2 chỗ trong `record`: đưa node nghe lại lên đầu và thêm node mới vào đầu.

### Hình vẽ bốn trường hợp gỡ node và các liên kết phải sửa

**1. Node ở đầu (`A` là `head`, có `B` đứng sau):**
```text
Trước:  head -> [A] <-> [B] <-> [C] <- tail
Sau:            head -> [B] <-> [C] <- tail   (B.prev = None)
```

**2. Node ở giữa (`B` có cả `A` trước và `C` sau):**
```text
Trước:  head -> [A] <-> [B] <-> [C] <- tail
Sau:    head -> [A] <---------> [C] <- tail   (A.next = C, C.prev = A)
```

**3. Node ở cuối (`C` là `tail`, có `B` đứng trước):**
```text
Trước:  head -> [A] <-> [B] <-> [C] <- tail
Sau:    head -> [A] <-> [B] <- tail           (B.next = None)
```

**4. Node duy nhất (`A` vừa là `head` vừa là `tail`):**
```text
Trước:  head -> [A] <- tail
Sau:    head = None, tail = None
```

| Trường hợp | Liên kết phải sửa |
|---|---|
| Node ở đầu | `head = node.next`; `node.next.prev = None`; `node.prev = None`, `node.next = None`; `size -= 1` |
| Node ở giữa | `node.prev.next = node.next`; `node.next.prev = node.prev`; `node.prev = None`, `node.next = None`; `size -= 1` |
| Node ở cuối | `tail = node.prev`; `node.prev.next = None`; `node.prev = None`, `node.next = None`; `size -= 1` |
| Node duy nhất | `head = None`; `tail = None`; `node.prev = None`, `node.next = None`; `size -= 1` |

## 3. Mã giả của `record` (đủ bốn nhánh)

```text
HÀM record(code, title):
    norm_code  <- xóa khoảng trắng hai đầu của code và chuyển thành chữ hoa
    norm_title <- xóa khoảng trắng hai đầu của title

    existing <- _find_node(norm_code)

    NẾU existing != None:
        // Nhánh 1: Bài đang ở đầu lịch sử (Bẫy 3)
        NẾU existing == head:
            TRẢ VỀ "Bài " + norm_code + " đang ở đầu lịch sử."

        // Nhánh 2: Nghe lại bài đã có trong lịch sử (Bẫy 2)
        _unlink_node(existing)
        _prepend_node(existing)
        TRẢ VỀ "Đã đưa lên đầu: " + existing.value

    // Bài chưa có trong lịch sử
    song_value <- norm_code + " - " + norm_title
    new_node   <- tạo Node(song_value)
    _prepend_node(new_node)

    // Nhánh 3: Vượt quá giới hạn limit (Bẫy 4)
    NẾU size > limit:
        oldest <- tail
        _unlink_node(oldest)
        TRẢ VỀ "Đã ghi: " + song_value + " (bỏ bài cũ nhất: " + oldest.value + ")"

    // Nhánh 4: Bài mới, chưa vượt giới hạn
    TRẢ VỀ "Đã ghi: " + song_value
```

## 4. Big-O thời gian ($n$ là số bài trong lịch sử)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `record` | $O(n)$ | Phải duyệt danh sách từ `head` để kiểm tra bài đã tồn tại hay chưa (`_find_node`). Các thao tác chèn đầu và gỡ node là $O(1)$. |
| `remove_song` | $O(n)$ | Phải duyệt danh sách từ `head` để tìm node có mã bài tương ứng (`_find_node`); bước gỡ node `_unlink_node` là $O(1)$. |
| `to_lines` | $O(n)$ | Duyệt toàn bộ $n$ node từ `head` theo `next` để tạo danh sách chuỗi kết quả. |
| `to_lines_oldest_first` | $O(n)$ | Duyệt toàn bộ $n$ node từ `tail` theo `prev` để tạo danh sách chuỗi kết quả. |

Trong `record`: bước $O(n)$ là **tìm kiếm bài hát đã tồn tại trong danh sách** (`_find_node`), bước $O(1)$ là **chuẩn hóa chuỗi, tạo node mới, gỡ node (`_unlink_node` — gồm cả bỏ bài cũ nhất ở `tail`) và đưa node lên đầu (`_prepend_node`)**.
