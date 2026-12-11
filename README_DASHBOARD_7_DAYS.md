# QUÁ TRÌNH PHÁT TRIỂN WEB DASHBOARD TRONG 7 NGÀY

## 1. Giới thiệu

Web Dashboard là giao diện giám sát và quản lý dữ liệu cảm biến trong hệ thống IoT quản lý phòng máy. Hệ thống cho phép người dùng theo dõi thông tin cảm biến, xem dữ liệu lịch sử, quan sát biểu đồ và giám sát trạng thái thiết bị.

Dashboard được xây dựng bằng Python FastAPI kết hợp HTML, CSS và JavaScript. Dữ liệu được lưu trữ và truy vấn thông qua InfluxDB Cloud, kết hợp với MQTT và hệ thống xử lý dữ liệu tại Edge Gateway.

## 2. Công nghệ sử dụng

| Công nghệ | Vai trò |
|---|---|
| Python | Ngôn ngữ lập trình Backend |
| FastAPI | Xây dựng API phục vụ Dashboard |
| HTML | Xây dựng cấu trúc giao diện |
| CSS | Thiết kế và định dạng giao diện |
| JavaScript | Xử lý tương tác và biểu đồ |
| InfluxDB Cloud | Lưu trữ và truy vấn dữ liệu cảm biến |
| MQTT Mosquitto | Truyền nhận dữ liệu cảm biến |
| SQLite | Lưu trữ dữ liệu tạm thời tại Edge |
| GitHub Codespaces | Môi trường phát triển và kiểm thử |

## 3. Quá trình thực hiện trong 7 ngày

### Ngày 1: Khảo sát yêu cầu và lên ý tưởng

- Xác định mục tiêu xây dựng Web Dashboard cho hệ thống quản lý phòng máy.
- Xác định các thông tin cần hiển thị như nhiệt độ, độ ẩm, nồng độ khí và trạng thái cảnh báo.
- Tìm hiểu cách kết nối giữa Dashboard, Backend và hệ thống lưu trữ dữ liệu.
- Phác thảo bố cục giao diện tổng quan.

**Kết quả:** Xác định được chức năng chính và kiến trúc tổng thể của Dashboard.

### Ngày 2: Xây dựng Backend và API

- Khởi tạo dự án sử dụng Python và FastAPI.
- Xây dựng các API phục vụ việc lấy dữ liệu cảm biến.
- Thiết lập kết nối giữa Backend và InfluxDB Cloud.
- Cấu hình các biến môi trường để quản lý thông tin kết nối.

**Kết quả:** Backend có khả năng khởi chạy và kết nối đến InfluxDB Cloud.

### Ngày 3: Thiết kế giao diện Dashboard

- Xây dựng cấu trúc trang Dashboard bằng HTML.
- Sử dụng CSS để định dạng giao diện.
- Thiết kế các khu vực hiển thị thông tin cảm biến.
- Xây dựng các thành phần biểu đồ và khu vực theo dõi dữ liệu.

**Kết quả:** Hoàn thành giao diện Dashboard cơ bản.

### Ngày 4: Tích hợp dữ liệu cảm biến

- Kết nối giao diện với các API được xây dựng từ FastAPI.
- Lấy dữ liệu cảm biến từ InfluxDB Cloud.
- Hiển thị nhiệt độ, độ ẩm và các thông số môi trường.
- Xây dựng biểu đồ thể hiện sự thay đổi của dữ liệu theo thời gian.

**Kết quả:** Dashboard có thể hiển thị dữ liệu cảm biến được lưu trữ trên Cloud.

### Ngày 5: Xây dựng chức năng lọc dữ liệu

- Xây dựng chức năng lựa chọn ngày cần xem dữ liệu.
- Bổ sung bộ lọc thời gian bắt đầu và kết thúc.
- Xử lý truy vấn dữ liệu theo khoảng thời gian được lựa chọn.
- Kiểm tra tính chính xác của dữ liệu và biểu đồ sau khi lọc.

**Kết quả:** Người dùng có thể lựa chọn khoảng thời gian để xem dữ liệu lịch sử.

### Ngày 6: Hoàn thiện biểu đồ và cập nhật dữ liệu

- Bổ sung chế độ xem dữ liệu trong 30 phút gần nhất.
- Xây dựng chức năng tự động cập nhật dữ liệu định kỳ.
- Hoàn thiện chức năng trở về chế độ theo dõi mặc định.
- Kiểm tra các trường hợp lọc sai thời gian và dữ liệu không tồn tại.
- Điều chỉnh giao diện để dễ quan sát và sử dụng.

**Kết quả:** Dashboard hỗ trợ cả xem dữ liệu lịch sử và theo dõi dữ liệu gần thời gian thực.

### Ngày 7: Kiểm thử và hoàn thiện

- Kiểm tra khả năng kết nối giữa MQTT, Edge Gateway, InfluxDB và Dashboard.
- Kiểm tra việc truy vấn và hiển thị dữ liệu.
- Kiểm tra các chức năng lọc thời gian và cập nhật biểu đồ.
- Sửa lỗi phát sinh trong quá trình vận hành.
- Hoàn thiện mã nguồn và cập nhật dự án lên GitHub.

**Kết quả:** Hoàn thiện phiên bản Web Dashboard phục vụ việc giám sát dữ liệu cảm biến của hệ thống IoT quản lý phòng máy.

## 4. Kết quả đạt được

Sau 7 ngày thực hiện, Web Dashboard đã xây dựng được các chức năng chính:

1. Hiển thị thông tin cảm biến từ hệ thống IoT.
2. Trực quan hóa dữ liệu bằng biểu đồ.
3. Truy vấn dữ liệu lịch sử theo ngày và khoảng thời gian.
4. Theo dõi dữ liệu trong 30 phút gần nhất.
5. Tự động cập nhật dữ liệu định kỳ.
6. Kết nối với hệ thống lưu trữ dữ liệu InfluxDB Cloud.

## 5. Khó khăn và hướng khắc phục

| Khó khăn | Hướng khắc phục |
|---|---|
| Kết nối giữa Backend và InfluxDB | Kiểm tra URL, Token, Organization và Bucket |
| Sai đường dẫn file cấu hình `.env` | Sử dụng đường dẫn tương đối phù hợp với môi trường triển khai |
| Dữ liệu SQLite không đồng nhất | Kiểm tra đường dẫn database giữa Edge Service và Sync Worker |
| Truy vấn dữ liệu theo thời gian | Điều chỉnh điều kiện truy vấn và khoảng thời gian |
| Biểu đồ không hiển thị đúng dữ liệu | Kiểm tra dữ liệu API trả về và xử lý JavaScript |

## 6. Kết luận

Quá trình phát triển Web Dashboard giúp xây dựng được giao diện giám sát dữ liệu cảm biến, kết nối với hệ thống Backend và nền tảng lưu trữ Cloud.

Thông qua quá trình thực hiện, nhóm đã vận dụng các kiến thức về lập trình Web, API, cơ sở dữ liệu, giao tiếp MQTT và điện toán đám mây để xây dựng một hệ thống giám sát IoT có khả năng mở rộng và phát triển thêm trong tương lai.

**Repository:** https://github.com/Thanz1/IOT_QLPHONGMAY