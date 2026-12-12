# Hệ thống Giám sát Môi trường Phòng máy Edge–Cloud (IOT_QLPHONGMAY)

Hệ thống IoT giám sát nhiệt độ, độ ẩm và nồng độ CO2 theo thời gian thực tại các phòng thực hành máy tính. Dữ liệu từ các nút cảm biến ESP32-S3 được truyền qua MQTT về Edge Gateway để xử lý cảnh báo cục bộ độ trễ thấp (dưới 1 ms), lưu đệm chống mất dữ liệu (Store-and-Forward bằng SQLite) khi mất mạng, đồng bộ chọn lọc lên InfluxDB Cloud và hiển thị trực quan qua Web Dashboard cùng Grafana Cloud.

## Yêu cầu

* Phần cứng (tùy chọn khi chạy mô phỏng): Vi điều khiển ESP32-S3, cảm biến DHT22 (GPIO 6), đèn LED cảnh báo cục bộ (GPIO 2).
* Phần mềm và công cụ:
  * Python 3.10+ (khuyến nghị Python 3.12)
  * Docker Desktop và Docker Compose (chạy Mosquitto MQTT Broker cổng 1883)
  * ESP-IDF v5.5.5 (nếu biên dịch và nạp firmware cho ESP32-S3)
  * PowerShell (Windows) hoặc Bash
* Tài khoản đám mây:
  * InfluxDB Cloud (đã tạo Organization và Bucket lab_monitoring)
  * Grafana Cloud (để trực quan hóa dữ liệu thời gian thực và theo dõi trạng thái phòng máy)

## Hướng dẫn tạo và cấu hình API Token InfluxDB Cloud

### 1. Tạo API Token ở đâu và như thế nào trên InfluxDB Cloud
1. Đăng nhập vào giao diện web InfluxDB Cloud.
2. Ở thanh menu bên trái, vào mục Data (Load Data) rồi chọn tab API Tokens.
3. Bấm nút + Generate API Token rồi chọn Custom API Token.
4. Nhập phần Description (ví dụ: lab_monitoring).
5. Tại mục Buckets -> Individual Bucket Names, chọn bucket lab_monitoring và tích chọn cả Read và Write.
6. Bấm Generate, sau đó copy ngay chuỗi token (chỉ hiển thị đầy đủ một lần lúc tạo). Nếu có token cũ từng bị lộ hoặc không dùng nữa, hãy thu hồi/xóa ngay trong danh sách API Tokens.

### 2. Dán token vào đâu
1. Tạo tệp .env từ tệp mẫu .env.example (hoặc mở tệp .env hiện có trên máy):
   copy edge_gateway\.env.example edge_gateway\.env
   (Nếu mã nguồn đọc tệp .env ở thư mục gốc dự án, hãy kiểm tra đường dẫn nạp biến môi trường trong edge_gateway/sync_worker.py và web_dashboard/app.py để đặt/đồng bộ đúng vị trí).
2. Mở tệp .env, dán token vào dòng INFLUX_TOKEN= và lưu lại (Ctrl + S):
   INFLUX_URL=https://us-east-1-1.aws.cloud2.influxdata.com
   INFLUX_ORG=TDMU_NCKH
   INFLUX_BUCKET=lab_monitoring
   INFLUX_TOKEN=dan_chuoi_token_moi_cua_ban_vao_day
3. Lưu ý bảo mật: Không commit tệp .env thật lên GitHub (đã được chặn trong .gitignore). Chỉ đưa tệp .env.example để trống giá trị token lên repo.

## Cấu hình tên Wi-Fi, mật khẩu và MQTT cho Firmware ESP32-S3

Mở tệp cấu hình firmware tại:
firmware/esp32_s3_lab_node/main/config.h

Cập nhật các dòng thông số mạng theo môi trường thực tế:
#define WIFI_SSID               "TEN_WIFI_CUA_BAN"
#define WIFI_PASS               "MAT_KHAU_WIFI_CUA_BAN"
#define MQTT_BROKER_URI         "mqtt://192.168.1.6:1883"

* WIFI_SSID: Tên mạng Wi-Fi băng tần 2.4 GHz (ESP32-S3 không kết nối được Wi-Fi 5 GHz).
* WIFI_PASS: Mật khẩu Wi-Fi tương ứng.
* MQTT_BROKER_URI: Địa chỉ IPv4 của máy đang chạy Edge Gateway / Mosquitto Broker (xem bằng lệnh ipconfig trên máy chạy Edge Gateway, giữ nguyên cổng 1883).
* Lưu ý: Trước khi đẩy mã nguồn lên kho công khai, hãy đổi lại giá trị mẫu/placeholder (ví dụ "tenwwifi" và "mk") để không lộ thông tin mạng thật.

## Cài đặt và chạy hệ thống

### 1. Nhân bản repo, tạo môi trường ảo và cài thư viện Python
Mở PowerShell tại thư mục làm việc và chạy lần lượt:
git clone https://github.com/Thanz1/IOT_QLPHONGMAY.git
cd IOT_QLPHONGMAY
python -m venv venv_nckh
.\venv_nckh\Scripts\Activate.ps1
pip install -r requirements.txt

### 2. Khởi động hệ thống bằng script hoặc từng dịch vụ

Cách nhanh (trên Windows, chạy từ thư mục gốc dự án qua `run_project.ps1`):
* Khởi động toàn bộ hệ thống (Mosquitto Docker + Edge Service + Sync Worker + Web Dashboard):
  .\run_project.ps1
  (hoặc .\run_project.ps1 -Mode all)
* Khởi động toàn bộ hệ thống kèm trình giả lập cảm biến chạy nền:
  .\run_project.ps1 -IncludeSim
* Chỉ chạy tầng Gateway (Mosquitto Docker + edge_service.py + sync_worker.py):
  .\run_project.ps1 -Mode gateway
* Chỉ chạy Web Dashboard (FastAPI/Uvicorn trên cổng 8000):
  .\run_project.ps1 -Mode web
* Chạy bộ giả lập cảm biến trên terminal hiện tại:
  .\run_project.ps1 -Mode sim
* Dừng toàn bộ tiến trình Python của dự án và hạ Docker Compose:
  .\run_project.ps1 -Mode stop

Cách chạy từng thành phần theo thứ tự (khi cần chạy thủ công):
1. Khởi động Mosquitto MQTT Broker qua Docker:
   cd edge_gateway
   docker compose up -d
   cd ..
2. Chạy dịch vụ xử lý biên và bộ đệm SQLite:
   python edge_gateway/edge_service.py
3. Chạy tiến trình đồng bộ dữ liệu lên InfluxDB Cloud:
   python edge_gateway/sync_worker.py
4. Chạy Web Dashboard (FastAPI):
   uvicorn web_dashboard.app:app --host 0.0.0.0 --port 8000
5. Chạy bộ giả lập cảm biến (dùng khi kiểm thử không cần cắm mạch ESP32-S3 thật):
   python experiments/sensor_simulator.py

### 3. Biên dịch và nạp Firmware ESP32-S3 (ESP-IDF v5.5.5)
Mở terminal môi trường ESP-IDF v5.5.5 tại firmware/esp32_s3_lab_node và chạy:
idf.py set-target esp32s3
idf.py build
idf.py -p COM3 flash monitor
(Thay COM3 bằng cổng COM thực tế của ESP32-S3 trên máy bạn).

## Địa chỉ truy cập Web Dashboard

Khi Web Dashboard đang chạy ở cổng 8000, mở trình duyệt và truy cập:
* Trên máy đang chạy server: http://localhost:8000 (hoặc http://127.0.0.1:8000)
* Trên máy khác cùng mạng nội bộ/phòng máy: http://<IP_MAY_CHU>:8000 (ví dụ http://192.168.1.6:8000, xem IP máy chủ bằng lệnh ipconfig).

## Hướng dẫn kết nối và sử dụng Grafana Cloud

1. Đảm bảo sync_worker.py đã đồng bộ dữ liệu thành công lên bucket lab_monitoring của InfluxDB Cloud.
2. Đăng nhập vào Grafana Cloud, mở Connections -> Data sources -> chọn Add data source -> chọn InfluxDB.
3. Cấu hình nguồn dữ liệu InfluxDB:
   * Query Language: chọn Flux.
   * URL: nhập địa chỉ InfluxDB Cloud (ví dụ https://us-east-1-1.aws.cloud2.influxdata.com).
   * Auth: bật/nhập Token của API Token có quyền đọc bucket lab_monitoring.
   * InfluxDB Details: điền Organization (TDMU_NCKH), Default Bucket (lab_monitoring), sau đó bấm Save & test để kiểm tra kết nối.
4. Tạo Dashboard trên Grafana Cloud:
   * Vào Dashboards -> New -> New dashboard -> Add visualization.
   * Chọn data source InfluxDB vừa tạo, viết truy vấn dữ liệu từ bucket lab_monitoring (theo nhiệt độ, độ ẩm, CO2 và thiết bị/node) rồi chọn kiểu biểu đồ phù hợp.
   * Nếu repo có tệp cấu hình/dashboard mẫu trong cloud_config/, có thể nhập (Import) JSON từ thư mục đó để dựng nhanh biểu đồ.
   * Bấm Save dashboard để lưu lại.

## Biến môi trường

Không lưu token hoặc thông tin nhạy cảm trực tiếp trong mã nguồn. Các biến cần khai báo trong tệp .env:

| Biến | Mô tả | Ví dụ |
| :--- | :--- | :--- |
| INFLUX_URL | Đường dẫn cụm máy chủ InfluxDB Cloud | https://us-east-1-1.aws.cloud2.influxdata.com |
| INFLUX_ORG | Tên Organization trên InfluxDB Cloud | TDMU_NCKH |
| INFLUX_BUCKET | Tên Bucket lưu dữ liệu phòng máy | lab_monitoring |
| INFLUX_TOKEN | API Token có quyền Read/Write trên bucket | (điền token cá nhân) |

## Chạy test

Chạy bộ kiểm thử tự động từ thư mục gốc dự án:
pytest -q

## Cấu trúc thư mục

IOT_QLPHONGMAY/
├── .github/workflows/       # Cấu hình CI tự động chạy test (GitHub Actions)
├── cloud_config/            # Cấu hình mẫu cho InfluxDB Cloud & Grafana Cloud
├── edge_gateway/            # Mosquitto Docker, edge_service.py, SQLite buffer, sync_worker.py
├── experiments/             # Script giả lập cảm biến & kịch bản kiểm thử
├── firmware/                # Mã nguồn firmware ESP32-S3 (ESP-IDF v5.5.5)
├── tests/                   # Bộ kiểm thử tự động (pytest)
├── web_dashboard/           # Giao diện & API quản lý thiết bị (FastAPI + Chart.js)
├── .env.example             # Mẫu khai báo biến môi trường (không chứa bí mật)
├── .gitignore               # Loại trừ tệp nhạy cảm, log, DB, môi trường ảo và sản phẩm build
├── AI_USE.md                # Khai báo mức độ sử dụng công cụ AI trong dự án
├── README.md                # Tài liệu hướng dẫn cài đặt và vận hành
└── run_project.ps1          # Script khởi động và dừng toàn bộ hệ thống trên Windows

## Thành viên và phần việc

| Thành viên | MSSV | Vai trò và phần việc phụ trách |
| :--- | :--- | :--- |
| Vũ Trường Thành | 2324802010348 | Thiết kế kiến trúc 4 tầng Edge–Cloud; phát triển firmware ESP32-S3 (ESP-IDF v5.5.5: đọc cảm biến DHT22 GPIO 6, điều khiển LED cảnh báo GPIO 2, kết nối Wi-Fi/MQTT tự phục hồi, chuẩn hóa bản tin JSON); thiết lập bảo mật, CI/CD và tài liệu dự án. |
| Lê Thế Tuấn | (2324802010392) | Phát triển Web Dashboard (web_dashboard/app.py với FastAPI và Chart.js); xây dựng tính năng quản lý danh sách thiết bị, cấu hình ngưỡng cảnh báo động, lọc dữ liệu theo thời gian và xuất báo cáo CSV. |
| Trương Thành Lắm | (2324802010270) | Triển khai tầng Edge Gateway (Mosquitto MQTT Broker qua Docker cổng 1883, edge_service.py xử lý cảnh báo cục bộ < 1 ms, cơ chế Store-and-Forward với SQLite edge_buffer.db, sync_worker.py đồng bộ InfluxDB Cloud); cấu hình Grafana Cloud và kịch bản kiểm thử. |
## Video demo và minh chứng thực nghiệm

### Trương Thành Lắm – MSSV: [2324802010270]

**Phần công việc phụ trách:**

- Triển khai và kiểm thử hệ thống Edge Gateway.
- Tiếp nhận dữ liệu cảm biến thông qua giao thức MQTT.
- Xử lý dữ liệu bằng thuật toán trung bình trượt và cảnh báo cục bộ.
- Lưu đệm dữ liệu bằng SQLite.
- Đồng bộ dữ liệu lên InfluxDB Cloud theo cơ chế Store-and-Forward.
- Kiểm thử quá trình vận hành hệ thống bằng dữ liệu cảm biến mô phỏng trên máy tính cá nhân.
- Khắc phục lỗi nạp cấu hình môi trường khi triển khai hệ thống.

**Kết quả thực nghiệm:**

- Tiếp nhận và xử lý thành công dữ liệu nhiệt độ, độ ẩm và CO₂.
- Phát hiện và cảnh báo các trường hợp vượt ngưỡng tại Edge.
- Đồng bộ thành công dữ liệu từ SQLite lên InfluxDB Cloud.
- Hiển thị dữ liệu và biểu đồ môi trường trên Web Dashboard.

**Video minh chứng:** [Xem video demo của Trương Thành Lắm](https://drive.google.com/file/d/11lBEHGK6U-OYoENiI9XdC1dVXEFbN-pV/view?usp=sharing)