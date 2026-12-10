# Hệ thống Giám sát Môi trường Phòng máy Edge–Cloud (IOT_QLPHONGMAY)

Hệ thống IoT giám sát nhiệt độ, độ ẩm và nồng độ CO2 theo thời gian thực tại các phòng thực hành máy tính. Dữ liệu từ các nút cảm biến ESP32-S3 được truyền qua MQTT về Edge Gateway để xử lý cảnh báo cục bộ độ trễ thấp (dưới 1 ms), lưu đệm chống mất dữ liệu (Store-and-Forward bằng SQLite) khi mất mạng, đồng bộ chọn lọc lên InfluxDB Cloud và hiển thị trực quan qua Web Dashboard cùng Grafana Cloud.

## Yêu cầu

* **Phần cứng (tùy chọn khi chạy mô phỏng):** Vi điều khiển ESP32-S3, cảm biến DHT22 (GPIO 6), đèn LED cảnh báo cục bộ (GPIO 2).
* **Phần mềm & Công cụ:**
  * Python 3.10+ (khuyến nghị Python 3.12)
  * Docker & Docker Compose (chạy Mosquitto MQTT Broker cổng `1883`)
  * ESP-IDF v5.5.5 (nếu biên dịch và nạp firmware cho ESP32-S3)
  * PowerShell (Windows) hoặc Bash
* **Tài khoản đám mây:**
  * InfluxDB Cloud (đã tạo Organization và Bucket `lab_monitoring`)
  * Grafana Cloud (tùy chọn, dùng để trực quan hóa bổ sung)

## Cài đặt và chạy

### 1. Nhân bản kho mã nguồn và tạo môi trường ảo Python

```powershell
git clone [https://github.com/Thanz1/IOT_QLPHONGMAY.git](https://github.com/Thanz1/IOT_QLPHONGMAY.git)
cd IOT_QLPHONGMAY
python -m venv venv_nckh
.\venv_nckh\Scripts\Activate.ps1
pip install -r requirements.txt
