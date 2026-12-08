# Phân tích lỗi: tính năng "Phát ngay"

## 1. Vì sao số bài thành 5 sau lần gọi đầu? Thiếu dòng lệnh nào?

- Trong `play_now`, lệnh `playlist.add_first(code)` gọi phương thức `add_first`, và bên trong `add_first` có dòng `self.size += 1` làm tăng `size` lên 1.
- Khi gỡ node `ZM003` khỏi giữa danh sách (`prev.next = prev.next.next`), hàm lại không giảm `size`. Do đó thiếu dòng `playlist.size -= 1` khi gỡ node để bù lại cho lần `add_first` ngay sau đó.

## 2. Lần gọi thứ hai: tail trỏ tới node nào sau khi gỡ? Lệnh cần thêm

- Ở lần gọi thứ hai (`play_now(playlist, "ZM004")`), `ZM004` đang là node cuối cùng nên `playlist.tail` trỏ tới node `ZM004` cũ.
- Khi gỡ bằng `prev.next = prev.next.next` (lúc này `prev` là `ZM002`, `prev.next` thành `None`), node `ZM004` cũ đã tách khỏi danh sách nhưng `playlist.tail` vẫn trỏ tới node `ZM004` cũ đó thay vì lùi về `ZM002`.
- Cần thêm lệnh cập nhật `tail` ngay tại chỗ gỡ node (khi `prev.next` vừa gỡ chính là `playlist.tail`, hoặc khi `prev.next is None` sau khi nối):
  ```python
  if target is playlist.tail:
      playlist.tail = prev
  ```

## 3. Lần gọi thứ ba: vì sao có hai bài ZM004?

- Vòng `while` duyệt từ `prev = playlist.head` và chỉ kiểm tra `prev.next.value == code`, nên không bao giờ xét tới bản thân node `head`.
- Khi `ZM004` đang ở đầu danh sách, vòng `while` chạy tới cuối mà không tìm thấy `ZM004` ở các node phía sau nên không gỡ gì cả; sau đó hàm vẫn chạy xuống `playlist.add_first("ZM004")`, chèn thêm một node `ZM004` mới lên đầu khiến danh sách có hai bài `ZM004`.

## 4. Lần gọi với ZM999: vì sao bài vẫn được thêm và hàm trả True?

- Khi tìm `ZM999` (không có trong danh sách), vòng `while` duyệt hết danh sách cho đến khi `prev.next is None` rồi thoát vòng lặp mà không hề kiểm tra xem đã tìm thấy node cần gỡ hay chưa.
- Vì `playlist.add_first(code)` và `return True` nằm vô điều kiện ngay sau vòng `while`, nên dù không tìm thấy, `ZM999` vẫn bị chèn vào đầu danh sách và hàm vẫn trả về `True`.

## 5. Vì sao ZM005 không xuất hiện?

- Từ lần gọi thứ hai (gỡ `ZM004` ở cuối), `playlist.tail` không được cập nhật mà vẫn trỏ vào node `ZM004` cũ đã bị tách khỏi chuỗi liên kết bắt đầu từ `head`.
- Khi gọi `playlist.add_last("ZM005")`, phương thức `add_last` gắn `ZM005` vào sau `self.tail` (tức là nối vào sau node `ZM004` cũ bị tách rời) rồi cập nhật `self.tail` sang `ZM005`.
- Vì node `ZM002` (node cuối thật sự của danh sách chính) có `next = None`, nên khi duyệt từ `head` sẽ dừng ở `ZM002` và không bao giờ đi tới `ZM005`.

## 6. Vì sao danh sách rỗng báo AttributeError?

- Trên danh sách rỗng, `playlist.head` là `None`, nên `prev = playlist.head` cũng mang giá trị `None`.
- Ngay ở điều kiện vòng lặp `while prev.next is not None:`, Python truy cập thuộc tính `.next` của `None`, dẫn đến lỗi `AttributeError: 'NoneType' object has no attribute 'next'`.

## 7. Các trường hợp play_now phải kiểm tra và giá trị trả về

| Trường hợp | Việc cần làm | Trả về |
|---|---|---|
| Danh sách rỗng | Không thay đổi danh sách, dừng ngay | `False` |
| Bài đã ở đầu | Không cần gỡ hay chèn lại, giữ nguyên danh sách | `True` |
| Bài ở giữa | Nối `prev.next = target.next`, giảm `size` đi 1, gọi `add_first(code)` | `True` |
| Bài ở cuối | Nối `prev.next = None`, cập nhật `playlist.tail = prev`, giảm `size` đi 1, gọi `add_first(code)` | `True` |
| Không có bài | Không thay đổi danh sách sau khi duyệt hết | `False` |

## 8. Big-O thời gian của play_now và lý do

- Độ phức tạp thời gian của `play_now` là **$O(n)$**, với $n$ là số bài trong danh sách phát.
- **Lý do:** Thao tác gỡ node (đổi con trỏ `prev.next`, cập nhật `tail`, giảm `size`) và chèn lên đầu (`add_first`) đều tốn $O(1)$. Tuy nhiên, vì đây là danh sách liên kết đơn không có chỉ mục truy cập trực tiếp, vòng lặp `while` phải duyệt tuần tự từ `head` để tìm node có `value == code` — trong trường hợp xấu nhất (bài ở cuối hoặc không có trong danh sách) phải duyệt qua toàn bộ $n$ node, nên chi phí tìm kiếm quyết định độ phức tạp là $O(n)$.
