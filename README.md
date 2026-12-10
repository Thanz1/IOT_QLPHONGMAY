# Báo cáo Đóng góp Cá nhân — Phần Firmware & Edge Gateway (01/12/2026 – 08/12/2026)

* **Thành viên thực hiện:** Vũ Trường Thành (MSSV: 2324802010348)
* **Phạm vi đóng góp:** Thiết kế kiến trúc tổng thể 4 tầng Edge–Cloud; phát triển trọn vẹn tầng **Firmware ESP32-S3** và tầng **Edge Gateway** (MQTT Broker, dịch vụ xử lý biên, lưu đệm SQLite Store-and-Forward, đồng bộ dữ liệu lên InfluxDB Cloud).

## Chi tiết công việc thực hiện theo từng ngày (01/12/2026 – 08/12/2026)

### Ngày 01/12/2026 — Khởi tạo cấu trúc dự án Firmware ESP32-S3 & cấu hình phần cứng
* Mở workspace dự án trên VS Code, tạo cây thư mục `firmware/esp32_s3_lab_node/` và thư mục mã nguồn `firmware/esp32_s3_lab_node/main/`.
* Tạo tệp cấu hình `firmware/esp32_s3_lab_node/CMakeLists.txt` và `firmware/esp32_s3_lab_node/main/CMakeLists.txt` để khai báo thành phần biên dịch cho ESP-IDF v5.5.5.
* Tạo tệp `firmware/esp32_s3_lab_node/main/config.h`: định nghĩa chân phần cứng (`DHT_GPIO = GPIO_NUM_6`, `STATUS_LED_GPIO = GPIO_NUM_2`), chu kỳ lập lịch (`SENSOR_READ_INTERVAL_MS = 2000`, `MQTT_PUBLISH_INTERVAL_MS = 5000`, `WIFI_RETRY_INTERVAL_MS = 10000`), định danh thiết bị (`NODE_ID`, `MQTT_TOPIC`) và các ngưỡng cảnh báo cục bộ (`TEMP_WARN_THRESHOLD`, `HUM_WARN_THRESHOLD`, `CO2_RED_PPM`).

### Ngày 02/12/2026 — Lập trình kết nối Wi-Fi 2.4 GHz & MQTT Client tự phục hồi
* Tạo và triển khai các hàm kết nối mạng trong `firmware/esp32_s3_lab_node/main/main.cpp` dựa trên thư viện `esp_wifi` và `mqtt_client` của ESP-IDF.
* Viết trình xử lý sự kiện Wi-Fi (`wifi_event_handler`) để tự động kết nối lại mỗi 10 giây khi rớt mạng mà không làm treo vòng lặp đọc cảm biến.
* Cấu hình `esp_mqtt_client_init` kết nối tới Mosquitto Broker (`MQTT_BROKER_URI`), xử lý trạng thái kết nối/ngắt kết nối và kiểm thử truyền thử bản tin lên topic `lab/<node_id>/sensors`.

### Ngày 03/12/2026 — Đọc cảm biến DHT22, lập lịch không chặn & cảnh báo tại chỗ
* Bổ sung driver đọc cảm biến nhiệt độ, độ ẩm DHT22 trên chân `GPIO 6` và mô hình hóa/đọc giá trị nồng độ CO2 trong `firmware/esp32_s3_lab_node/main/main.cpp`.
* Cài đặt bộ lập lịch không chặn dùng `esp_timer_get_time()` để tách biệt chu kỳ đọc cảm biến (2 giây/lần) và chu kỳ gửi MQTT (5 giây/lần).
* Viết hàm đóng gói dữ liệu thành chuỗi JSON chuẩn hóa (`node_id`, `temperature`, `humidity`, `co2`, `status`) và hàm điều khiển đèn LED cảnh báo tại `GPIO 2` sáng/nhấp nháy ngay tại nút cảm biến khi thông số vượt ngưỡng cài đặt.

### Ngày 04/12/2026 — Dựng tầng Edge Gateway & Mosquitto MQTT Broker bằng Docker
* Tạo thư mục `edge_gateway/` cùng các thư mục con `edge_gateway/mosquitto/config/`, `edge_gateway/mosquitto/data/`, `edge_gateway/mosquitto/log/`.
* Tạo tệp `edge_gateway/mosquitto/config/mosquitto.conf` (cấu hình cổng `1883`, lưu log hoạt động) và `edge_gateway/docker-compose.yml` để đóng gói Mosquitto Broker chạy độc lập bằng Docker.
* Tạo tệp giả lập `experiments/sensor_simulator.py` để phát dữ liệu MQTT giả lập nhiều nút phòng máy, kiểm thử luồng nhận tin từ nút ESP32-S3 về Broker ổn định.

### Ngày 05/12/2026 — Phát triển dịch vụ xử lý biên thời gian thực (`edge_service.py`)
* Tạo tệp `edge_gateway/edge_service.py` sử dụng thư viện `paho-mqtt` đăng ký lắng nghe topic `lab/+/sensors` từ tất cả các nút cảm biến trong phòng máy.
* Viết logic phân tích dữ liệu JSON, kiểm tra ngưỡng bất thường (nhiệt độ, độ ẩm, CO2) và xuất cảnh báo tức thời ngay tại tầng biên với độ trễ dưới `1 ms` mà không cần chờ phản hồi từ Cloud.
* Ghi log vận hành chi tiết ra `edge_gateway/edge.log` phục vụ theo dõi trạng thái gói tin nhận được.

### Ngày 06/12/2026 — Xây dựng cơ chế lưu đệm chống mất dữ liệu Store-and-Forward với SQLite
* Thiết kế và tích hợp module quản lý cơ sở dữ liệu cục bộ SQLite (`edge_gateway/edge_buffer.db`) trực tiếp trong `edge_gateway/edge_service.py`.
* Tạo bảng lưu trữ bản ghi cảm biến gồm các trường thời gian, mã thiết bị, giá trị đo, mức cảnh báo và cột cờ trạng thái đồng bộ (`synced = 0` khi mới nhận).
* Kiểm thử kịch bản ngắt kết nối Internet trên máy Edge Gateway để xác nhận toàn bộ dữ liệu từ ESP32-S3 vẫn được lưu an toàn vào SQLite không thất thoát.

### Ngày 07/12/2026 — Lập trình tiến trình đồng bộ chọn lọc lên InfluxDB Cloud (`sync_worker.py`)
* Tạo tệp mẫu biến môi trường `.env.example` và `edge_gateway/.env.example` khai báo cấu trúc `INFLUX_URL`, `INFLUX_ORG`, `INFLUX_BUCKET`, `INFLUX_TOKEN`.
* Tạo tệp `edge_gateway/sync_worker.py` sử dụng `influxdb-client` và `python-dotenv`: định kỳ truy vấn các bản ghi có `synced = 0` trong `edge_buffer.db`, chuyển đổi sang cấu trúc `Point` của InfluxDB và đẩy theo lô (batch) lên bucket `lab_monitoring`.
* Viết cơ chế cập nhật `synced = 1` sau khi Cloud xác nhận ghi thành công, đồng thời giữ nguyên hàng đợi và tự động thử lại nếu mạng chập chờn; ghi nhật ký đồng bộ vào `edge_gateway/sync.log`.

### Ngày 08/12/2026 — Tự động hóa khởi chạy toàn hệ thống, dọn dẹp kho mã nguồn & kiểm thử tích hợp
* Tạo hai script tự động hóa ở thư mục gốc: `start_all.ps1` (khởi động tuần tự Docker Mosquitto, `edge_service.py`, `sync_worker.py` và Web Dashboard) và `stop_all.ps1` (dừng gọn toàn bộ tiến trình nền).
* Tạo và hoàn thiện `.gitignore` để loại trừ tệp chứa biến môi trường nhạy cảm (`.env`), tệp log (`*.log`), cơ sở dữ liệu cục bộ (`*.db`), thư mục môi trường ảo (`venv_nckh/`) và sản phẩm biên dịch (`build/`, `sdkconfig`).
* Chạy kiểm thử thông tuyến từ mạch ESP32-S3 → Edge Gateway (SQLite) → InfluxDB Cloud và kiểm tra phục hồi dữ liệu sau khi khôi phục kết nối mạng.
### Ngày 10/10/2026 - chỉnh lại khởi động dự án bằng 1 file duy nhất tên run_project.ps1
Video demo: 
