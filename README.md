# 🔍 Hệ thống Tra cứu Thông tin Tiểu thương (ExcelSearch)

Ứng dụng web nội bộ xây dựng bằng **Python & Streamlit**, hỗ trợ quét, đọc và tra cứu nhanh thông tin tiểu thương từ nhiều file Excel (`.xlsx`, `.xls`) phân theo từng chợ/khu vực.

---

## ✨ Tính năng nổi bật

- **Tự động nhận diện tiêu đề bảng (Header):** Tự dò tìm dòng tiêu đề trong 15 dòng đầu của mỗi sheet, không yêu cầu tất cả các file Excel phải có cùng một mẫu cố định.
- **Bảo toàn định dạng dữ liệu:** Giữ nguyên số `0` ở đầu đối với Số điện thoại và Số CCCD.
- **Khử trùng lặp & Gộp hồ sơ thông minh:** Tự động nhận diện cùng một tiểu thương xuất hiện trên nhiều file/sheet khác nhau (dựa theo CCCD, SĐT hoặc Họ tên) để gộp thành một hồ sơ duy nhất và liệt kê rõ nguồn dữ liệu.
- **Phân nhóm trực quan theo từng chợ:** Kết quả tìm kiếm được gom nhóm gọn gàng theo từng thư mục chợ; kèm tab xem toàn bộ dữ liệu gốc theo từng bảng/sheet.
- **Hỗ trợ truy cập mạng nội bộ (LAN):** Cho phép nhiều máy tính và điện thoại trong cùng mạng cơ quan truy cập đồng thời.

---

## 📁 Cấu trúc thư mục

```text
ExcelSearch/
├── app.py                  # Mã nguồn chính của ứng dụng
├── start.bat               # File chạy nhanh trên Windows
├── requirements.txt        # Danh sách thư viện cần thiết
├── README.md               # Tài liệu hướng dẫn sử dụng
├── assets/                 # Tài nguyên giao diện (nếu có)
├── pages/                  # Các trang mở rộng (nếu có)
└── data/
    └── excel/              # Nơi chứa dữ liệu Excel phân theo từng chợ
        ├── Cho_A/
        │   └── danh_sach.xlsx
        └── Cho_B/
            └── thu_phi.xlsx