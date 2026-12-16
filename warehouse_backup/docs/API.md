# API Python và JSON phiên bản 1

Các module gọi hàm Python trực tiếp. Chạy ví dụ từ thư mục gốc. Các lớp kết quả nằm trong [core/models.py](../core/models.py).

## Dữ liệu đầu vào

Dùng `load_scenario(path)` cho tệp UTF-8 hoặc `parse_scenario(data)` cho dict từ trình chỉnh sửa. Cả hai trả về `Scenario`. Khi dữ liệu sai, hiển thị nội dung `ValueError` để người dùng sửa. Khi tệp thiếu hoặc không đọc được, xử lý `OSError`. Có thể gắn [schema](../data/scenario.schema.json) vào trình soạn thảo. Bộ đọc Python kiểm tra thêm các liên kết giữa các ID, độ dài hàng và tọa độ.

| Trường | Quy ước |
|---|---|
| version | Số nguyên 1 |
| grid | Mảng chuỗi hình chữ nhật. Dấu chấm là 1 phút, `5` là 5 phút, `#` là vật cản. |
| depot, tasks[].pickup | `[hàng, cột]` từ 0, trên ô dấu chấm. Python dùng tuple. Mỗi bước đi vào một ô kề theo bốn hướng. Điểm bắt đầu có chi phí 0. |
| slots[] | `id` là số nguyên dương, thứ tự thời gian tăng theo ID. `duration` là số phút nguyên dương. |
| robots[] | `id` dạng chuỗi, `available_slots` liệt kê ID slot có thể làm việc. Mảng rỗng nghĩa là nghỉ cả kỳ. |
| tasks[] | `id` dạng chuỗi và `pickup` bắt buộc. Không nhập thời lượng nhiệm vụ. Các trường ở dưới là tùy chọn. |
| earliest_slot, latest_slot | Khoảng cho phép gồm hai đầu mút. Mặc định từ slot đầu đến slot cuối. |
| eligible_robots | Danh sách ID robot đủ điều kiện. Bỏ trường này để cho phép tất cả. Mảng rỗng nghĩa là không robot nào đủ điều kiện. |
| after | Danh sách ID nhiệm vụ phải nằm ở slot sớm hơn. Tất cả phải thỏa. Mặc định rỗng. |

ID là duy nhất trong từng danh sách. Xem [ví dụ đầy đủ](../data/demo.json). Chỉnh dữ liệu bằng cách tạo Scenario mới và gọi lại simulate. Không lưu kết quả cũ vào tệp đầu vào.

## TV1 · Tìm đường

```python
from core.scenario import load_scenario
from path_planning import find_path

s = load_scenario()
route = find_path(s.grid, s.depot, s.tasks[0].pickup, algorithm="astar")
print(route.found, route.path, route.moves, route.cost, route.expanded, route.runtime_ms)
```

- `find_path(grid, start, goal, algorithm="astar") -> PathResult`. Tên đã đăng ký gồm `bfs`, `dfs`, `ucs`, `greedy`, `astar`. Mỗi file thuật toán nhận ba tham số đầu. Hàm ngoài đo runtime.
- `path` là tuple chứa cả hai đầu mút. Trùng điểm trả về một điểm, 0 bước và 0 phút. Vô đường trả về `PathResult((), None, expanded)`, với `moves=None`. Điểm nằm ngoài bản đồ hoặc bị chặn gây ValueError.
- Đếm expanded khi thực sự mở rộng một node để sinh láng giềng. Bỏ qua node đích và bản ghi cũ trong hàng đợi. Không đo thời gian vẽ.

## TV2 · Lập lịch

```python
from core.scenario import load_scenario
from scheduling import solve_schedule
from simulation import plan_trips

s = load_scenario()
trips = plan_trips(s)
durations = {key: trip.duration for key, trip in trips.items()}
if all(n is not None for n in durations.values()):
    schedule = solve_schedule(s.tasks, s.robots, s.slots, durations,
                              method="backtracking", timeout_s=5)
    print(schedule.status, schedule.assignments, schedule.reason)
```

- `solve_schedule(tasks, robots, slots, durations, method="backtracking", timeout_s=None) -> ScheduleResult`. Mỗi task cần một số phút khứ hồi nguyên không âm. Thử riêng bằng [fixture test](../tests/test_csp.py).
- Phương thức gồm `backtracking`, `mrv`, `mrv_fc`. Hàm bên trong nhận `tasks, domains, deadline`. Mỗi miền chứa các cặp `(robot_id, slot_id)`. Dùng `compatible` để kiểm tra hai nhiệm vụ kể cả khi duyệt ngược thứ tự phụ thuộc.
- `deadline` là mốc tuyệt đối theo `time.perf_counter()` hoặc None. `timeout_s` chỉ áp dụng cho CSP, kiểm tra trong quá trình tìm kiếm. `runtime_ms` bao gồm xây miền và giải CSP.
- FEASIBLE có `assignments` dạng `{"A": ("R1", 1), ...}`. INFEASIBLE cần chứng minh vô nghiệm. TIMEOUT là hết thời gian. Hai trạng thái sau trả về dict rỗng. `reason` giải thích thêm.
- `calls` đếm lần vào hàm đệ quy kể cả gốc và lá. `backtracks` đếm lần gỡ một phép gán sau nhánh thất bại. Không cộng ứng viên bị bác trước khi gán.

## TV3 · Mô phỏng và hiển thị

```python
from core.scenario import load_scenario
from simulation import simulate

result = simulate(load_scenario())
for task_id, (robot, slot) in result.schedule.assignments.items():
    trip = result.trips[task_id]
    print(robot, slot, task_id, trip.duration, trip.outward.path, trip.returning.path)
```

`simulate(scenario, method="backtracking", timeout_s=None) -> SimulationResult` luôn gọi A* hai chiều. Nếu một chặng vô đường thì `duration=None` và hệ thống kết luận INFEASIBLE trước CSP. Khi nối hai đường cho hoạt ảnh, bỏ điểm đầu của lượt về để tránh lặp điểm lấy hàng. Khi chỉ so sánh các thuật toán tìm đường, gọi `find_path` riêng.

## TV4 · Thực nghiệm

`experiments.benchmark_search.rows(scenario, case_name)` và `experiments.benchmark_csp.rows(scenario, case_name)` sinh các hàng CSV. Vòng lặp duyệt registry để tự nhận phần mới của TV1 và TV2. Dùng cùng đầu vào cho các phương pháp, ghi lại seed và số lần lặp. Không tính đọc file, vẽ giao diện hay tìm đường vào thời gian CSP.
