# Kịch bản demo 4 người

Giải nén toàn bộ thư mục. Mở **Run Demo.cmd** trên Windows hoặc chạy
`python main.py --gui` tại thư mục chứa main.py. Cần Python 3.11 trở lên có Tkinter.
Không cần mạng. Dùng dữ liệu mặc định, chọn Backtracking và giữ giới hạn 5 giây.

## Người 1 · Tìm đường

1. Chọn nhiệm vụ A và Outbound. Bấm dòng BFS ở bảng dưới bên phải.
2. Chỉ ra 4 bước ngang trên hàng đầu. Thời gian là 1 + 5 + 5 + 1 = 12 phút.
3. Bấm A*. Đường vòng có 8 bước, mỗi bước 1 phút. Chọn Return để xem lượt về.
4. Giải thích sự khác nhau giữa phút di chuyển của robot và mili giây chạy thuật toán.
   Lịch luôn dùng A* hai chiều. Đổi thuật toán xem thử chỉ thay tuyến đang hiển thị.

## Người 2 · Lập lịch

1. Chỉ vào bảng bên phải. A và D cùng cần 16 phút. A phải làm trong Slot 1.
   D có hạn cuối là Slot 2 nhưng Slot 2 chỉ dài 12 phút. Vì thế A và D cần hai
   robot khác nhau trong Slot 1.
2. B cần 12 phút và phải sau A. C cần 8 phút và chỉ R2 được làm.
3. Bấm **Play schedule** ở tốc độ 2x hoặc 4x. Theo dõi các robot cùng rời S,
   đến điểm nhận và về lại S. Các ô Idle là thời gian robot không nhận đơn.
4. Thử BT + MRV và BT + MRV + FC. Giải thích số lần gọi và quay lui.
   Một lịch khác vẫn đúng nếu thỏa mọi ràng buộc.

## Người 3 · Tính lại khi điều kiện thay đổi

1. Chọn Slot 1, đổi 16 thành 15 và nhấn **Recalculate**. Kết quả INFEASIBLE.
   A không còn cặp robot và slot hợp lệ. Bảng không giữ lại lịch cũ.
2. Bấm **Reset** để khôi phục. Ở Slot 1 chọn R2 rồi bấm **Set off duty**.
   Lúc này A và D cùng cần R1 nên không có lịch. Bấm **Set available** để khôi phục.
3. Bấm ô chính giữa bản đồ, hàng 2 cột 2 tính từ 0. Kệ mới làm chuyến A tăng
   lên 24 phút. Bấm **Reset**. Có thể sửa nhiệm vụ bằng **Edit scenario**.
4. Trên mẫu gốc, đổi Limit (s) thành 0 và nhấn **Recalculate** để minh họa
   TIMEOUT. Chưa thể kết luận vô nghiệm. Đổi lại 5 và tính lại trước khi tiếp tục.

## Người 4 · Số liệu và kết luận

Mở results/comparison.html. Mở dòng grid_50_10_weighted để so sánh chi phí và số nút.
Đối chiếu csp_12_conflict với csp_12_feasible. Giải thích vì sao loại sớm xung đột có
thể tiết kiệm nhiều lần gọi nhưng việc lọc miền cũng tốn thời gian khi bài toán dễ.
Không khẳng định một phương pháp luôn nhanh hơn. Có thể kiểm tra lại dữ liệu trong CSV.

## Nếu máy trình chiếu gặp lỗi

- Kiểm tra `python --version` và `python -m tkinter`. Nếu lệnh python không có trên
  Windows, thử dùng `py -3` thay cho `python` khi máy có Python Launcher.
- Chạy `python main.py`, `python main.py data/infeasible.json` và
  `python main.py --timeout 0` để kiểm tra logic. Terminal không thay thế phần hoạt ảnh
  của buổi demo trực tiếp, nên hãy thử Tkinter trên máy trình chiếu trước.
- Không chỉnh tệp demo.json gốc. Dùng Save as để lưu bản sao cho các thử nghiệm riêng.
