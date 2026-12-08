"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    def _normalize_code(self, code):
        """Chuẩn hóa mã bài: bỏ khoảng trắng hai đầu và chuyển thành chữ hoa."""
        return code.strip().upper()

    def _find_node(self, normalized_code):
        """Tìm node có mã bài trùng khớp bằng cách duyệt từ head."""
        prefix = f"{normalized_code} - "
        current = self.head
        while current is not None:
            if current.value.startswith(prefix):
                return current
            current = current.next
        return None

    def _unlink_node(self, node):
        """Gỡ một node bất kỳ khỏi danh sách liên kết đôi trong O(1)."""
        # Cập nhật liên kết của node đứng trước (hoặc head nếu node ở đầu)
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next

        # Cập nhật liên kết của node đứng sau (hoặc tail nếu node ở cuối)
        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        # Ngắt hoàn toàn liên kết của node vừa gỡ để tránh tham chiếu treo
        node.prev = None
        node.next = None
        self.size -= 1

    def _prepend_node(self, node):
        """Đưa một node rời vào đầu danh sách liên kết đôi trong O(1)."""
        node.prev = None
        node.next = self.head

        if self.head is not None:
            # Danh sách đang có phần tử: nối ngược head cũ về node mới
            self.head.prev = node
        else:
            # Danh sách đang rỗng: node mới đồng thời là tail
            self.tail = node

        self.head = node
        self.size += 1

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        normalized_code = self._normalize_code(code)
        normalized_title = title.strip()

        existing_node = self._find_node(normalized_code)
        if existing_node is not None:
            if existing_node is self.head:
                return f"Bài {normalized_code} đang ở đầu lịch sử."
            self._unlink_node(existing_node)
            self._prepend_node(existing_node)
            return f"Đã đưa lên đầu: {existing_node.value}"

        song_value = f"{normalized_code} - {normalized_title}"
        new_node = Node(song_value)
        self._prepend_node(new_node)

        if self.size > self.limit:
            oldest_node = self.tail
            self._unlink_node(oldest_node)
            return f"Đã ghi: {song_value} (bỏ bài cũ nhất: {oldest_node.value})"

        return f"Đã ghi: {song_value}"

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        normalized_code = self._normalize_code(code)
        target_node = self._find_node(normalized_code)
        if target_node is None:
            return f"Không tìm thấy bài {normalized_code} trong lịch sử."

        self._unlink_node(target_node)
        return f"Đã xóa khỏi lịch sử: {target_node.value}"

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        if self.head is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        current = self.head
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.next
            index += 1
        return lines

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        if self.tail is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        current = self.tail
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.prev
            index += 1
        return lines


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
