# 🚀 Quick Start Guide

## Cách nhanh nhất để chạy ứng dụng

### Windows

#### Option 1: Sử dụng run.bat (Khuyến nghị)
```bash
run.bat
```
Script sẽ tự động:
- Tạo virtual environment (nếu chưa có)
- Cài đặt dependencies
- Chạy Flask server

#### Option 2: Manual
```bash
# 1. Tạo và kích hoạt virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Cài đặt dependencies
pip install -r requirements.txt

# 3. Chạy app
python app.py
```

### Mở trình duyệt
```
http://localhost:5000
```

---

## 📝 Test nhanh với demo

### 1. Chuẩn bị file test
- Cần file WSI: `.ndpi`, `.svs`, hoặc `.tif`
- Nếu không có, có thể download sample từ:
  - [OpenSlide test data](https://openslide.cs.cmu.edu/download/openslide-testdata/)
  - Ví dụ: CMU-1.svs (small virtual slide)

### 2. Upload và test
1. **Upload**: Kéo thả file vào vùng upload hoặc click "Chọn file"
2. **Zoom**: Scroll chuột để zoom in/out
3. **Pan**: Kéo chuột để di chuyển
4. **Lasso**: 
   - Click nút "Lasso"
   - Vẽ vòng quanh vùng có nhiều nhân tế bào
   - Nhả chuột để hoàn thành
5. **Segment**: Click "Segment & Count"
6. **Results**: Xem số lượng nhân và overlay màu xanh lá

---

## ⚠️ Troubleshooting nhanh

### Lỗi OpenSlide
```bash
# Tải OpenSlide cho Windows
https://openslide.org/download/

# Sau khi tải, giải nén và thêm vào PATH
# Hoặc copy openslide.dll vào thư mục Python
```

### Lỗi TensorFlow/StarDist
```bash
# Cài TensorFlow CPU version nếu không có GPU
pip uninstall tensorflow
pip install tensorflow-cpu==2.13.0
```

### Port 5000 đã được sử dụng
Sửa trong `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Đổi port
```

---

## 💡 Tips

### Tăng tốc segmentation
- Chọn vùng nhỏ hơn (khuyến nghị < 512x512 px)
- Model sẽ nhanh hơn trên vùng nhỏ

### Kết quả tốt nhất
- Chọn vùng có nhiều nhân tế bào rõ ràng
- Tránh vùng có nhiều artifact hoặc blur
- Model hoạt động tốt nhất với H&E staining

### Lưu kết quả
Hiện tại kết quả chưa được lưu tự động. Để save:
- Screenshot kết quả
- Hoặc modify code để export JSON/CSV

---

## 📊 Hiệu năng

| Kích thước vùng | Thời gian xử lý (CPU) |
|----------------|----------------------|
| 256 x 256      | ~2-3 giây           |
| 512 x 512      | ~5-8 giây           |
| 1024 x 1024    | ~20-30 giây         |
| 2048 x 2048    | ~60-120 giây        |

*Thời gian có thể khác nhau tùy cấu hình máy*

---

## 🎯 Workflow đề xuất

1. **Upload WSI** → Xem toàn bộ slide
2. **Zoom đến vùng quan tâm** → Tìm vùng có nhiều nhân
3. **Lasso chọn vùng nhỏ** → Test xem kết quả (< 512px)
4. **Nếu OK, chọn vùng lớn hơn** → Segment toàn bộ
5. **Clear và chọn vùng khác** → Tiếp tục phân tích

---

**Happy analyzing! 🔬**

