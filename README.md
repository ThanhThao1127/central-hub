# Central Hub

Cổng điều phối trung tâm cho hệ sinh thái các ứng dụng web **DA1–DA4**, triển khai tại `https://central-hub-0jsk.onrender.com`.

## Vai trò trong hệ thống
- Là trang đích thống nhất giới thiệu và điều hướng nhanh đến các đồ án vệ tinh (DA1–DA4) trên Render Cloud.
- Nhúng thanh điều hướng nổi dùng chung (**Hub Dock**) để chuyển đổi qua lại giữa các dịch vụ mà không cần quay lại danh sách thủ công.
- Giữ ngữ cảnh xác thực xuyên suốt các tên miền Render độc lập bằng cách kiểm tra `sso_token` và gắn `?sso_token=...` khi điều hướng.

## Cấu trúc thư mục
- `main.py`: Điểm vào của ứng dụng, khởi tạo server/API và định tuyến phục vụ giao diện cổng trung tâm.
- `static/index.html`: Giao diện chính của Central Hub (danh mục DA1–DA4, tích hợp điều hướng/Hub Dock và đồng bộ trạng thái hiển thị ở phía trình duyệt).
- `requirements.txt`: Danh sách thư viện Python phụ thuộc dùng cho môi trường cục bộ và build trên Render.
- `.python-version`: Chỉ định phiên bản Python mặc định cho môi trường triển khai.
- `.gitignore`: Loại trừ file tạm, dữ liệu nhạy cảm và môi trường cục bộ khỏi Git.
- `.venv/`: Môi trường ảo Python cục bộ (`Lib/`, `Scripts/`, `pyvenv.cfg`); không cần đưa vào mã nguồn triển khai.

## Tích hợp với Central SSO
- Điểm vào xác thực: `https://central-sso.onrender.com` (kèm `redirect_uri` quay về trang đích).
- Phía trình duyệt (`sso_client.js` / logic đồng bộ): đọc `sso_token` từ query, lưu `localStorage`, làm sạch tham số trên URL bằng `history.replaceState`, truy vấn thông tin người dùng (`GET /api/auth/me`) và cập nhật các hook giao diện (`data-sso-username`, `data-guest-banner`, `data-sso-login-btn`).
- Phía ứng dụng vệ tinh: kết hợp `POST /api/auth/sso-session` (`credentials: "include"`) và `sso_guard.py` để gắn session cookie bảo mật.

## Biến môi trường & lưu ý vận hành (Render)
- `SSO_BASE_URL`: URL gốc của dịch vụ Central SSO.
- `SSO_VERIFY_URL`: Endpoint xác minh token phía SSO.
- `SESSION_SECRET`: Khóa bí mật ký phiên làm việc.
- `COOKIE_SECURE`: Đặt `true` trên môi trường HTTPS.
- **Cold start & timeout:** Trên gói miễn phí của Render, dịch vụ có thể ngủ đông sau thời gian không hoạt động; cấu hình `SSO_TIMEOUT` (ví dụ `15.0s`) ở các dịch vụ xác thực chéo giúp giảm lỗi hết hạn chờ sớm.
```[cite: 1]

