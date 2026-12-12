# Edge Gateway Monitor — Trương Thành Lắm (2324802010270)

Phần bổ sung trên nhánh `feat/thanh-lam-edge-monitor`, phát triển với hỗ trợ AI; sinh viên trực tiếp vận hành và kiểm thử giao diện, ngắt/khôi phục Internet và thu thập minh chứng.

## Chạy trên Windows

Sau khi cấu hình môi trường và Docker theo README, chạy tại thư mục gốc:

```powershell
.\run_project.ps1 -IncludeSim
```

Trong terminal riêng:

```powershell
.\venv_nckh\Scripts\python.exe -m uvicorn edge_gateway.monitor_web:app --host 127.0.0.1 --port 8001
```

Mở http://localhost:8001. Dashboard đọc SQLite ở chế độ chỉ đọc; không cần Internet để hiển thị. Không chạy thêm simulator nếu đã dùng IncludeSim.

## Kiểm thử tự động

```powershell
.\venv_nckh\Scripts\python.exe experiments/test_node_filters.py
.\venv_nckh\Scripts\python.exe experiments/test_store_forward.py --count 60 --csv test_result.csv
```

Hai phép thử dùng SQLite tạm, gọi trực tiếp callback Edge; không dùng ESP32 vật lý. Phép thử Store-and-Forward sử dụng Cloud giả lập. Kết quả lần chạy sau khi tách bộ lọc: 12/12 bản ghi phân loại đúng trong kịch bản hai node; 60/60 bản ghi duy nhất đồng bộ tới Cloud giả lập, một bản ghi trùng không được lưu thêm. Độ trễ Edge trung bình 0.0193 ms, P95 0.030 ms trong phép thử đó.

## Kiểm thử gián đoạn Internet

1. Nhấn Bắt đầu trong mục Lịch sử thực nghiệm.
2. Quan sát dữ liệu khi có Internet, ngắt Internet nhưng giữ MQTT nội bộ và simulator hoạt động.
3. Khôi phục Internet, quan sát số bản ghi chờ giảm.
4. Nhấn Kết thúc và Xuất CSV lịch sử trước khi tải lại trang.

Minh chứng giao diện ngày 12/12/2026: 56 mẫu, tồn đọng cao nhất 41, tại thời điểm chụp 405/406 bản ghi được đánh dấu đồng bộ. Biểu đồ cho thấy tồn đọng tăng rồi giảm mạnh. Không suy ra tỷ lệ mất dữ liệu đầu cuối hoặc thời gian phục hồi chính xác nếu chưa đối chiếu event_id và thời điểm kết nối.

## Giới hạn

- Độ trễ Edge đo trước khi ghi SQLite, không phải độ trễ đầu cuối.
- Trạng thái đồng bộ lấy từ sync_status, không phải phép kiểm tra Cloud trực tiếp.
- Lịch sử phiên nằm trong bộ nhớ trang; tải lại trang sẽ mất lịch sử chưa xuất.
- Bộ lọc trung bình trượt 3 mẫu riêng theo node_id; trạng thái bộ lọc mất khi khởi động lại Edge.
- Không commit token, .env, cơ sở dữ liệu, log hoặc sản phẩm build.
