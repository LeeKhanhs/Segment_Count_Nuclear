# 🔬 WSI Nuclear Segmentation Viewer

Ứng dụng web ML-Ops local cho việc xem, phân đoạn và đếm nhân tế bào trên Whole Slide Image (WSI).

## ✨ Tính năng

- 📤 **Upload WSI**: Hỗ trợ nhiều định dạng (.ndpi, .svs, .tif, .mrxs, ...)
- 🔍 **Zoom In/Out**: Xem chi tiết ảnh với khả năng phóng to/thu nhỏ mượt mà
- ✨ **Lasso Tool**: Công cụ chọn vùng tự do giống Photoshop
- 🎯 **Nuclear Segmentation**: Sử dụng mô hình StarDist để phân đoạn nhân tế bào
- 📊 **Nuclear Counting**: Đếm số lượng nhân trong vùng được chọn
- 🎨 **Overlay Visualization**: Hiển thị kết quả với overlay màu xanh lá nhạt

## 🏗️ Kiến trúc

### Backend
- **Flask**: Web framework
- **OpenSlide**: Đọc và xử lý WSI
- **StarDist**: Model phân đoạn nhân tế bào (pretrained)
- **OpenCV & NumPy**: Xử lý ảnh

### Frontend
- **OpenSeadragon**: Viewer cho Whole Slide Image với zoom/pan mượt mà
- **Fabric.js**: Canvas manipulation cho Lasso tool
- **Vanilla JavaScript**: Logic ứng dụng

## 📋 Yêu cầu hệ thống

### Windows
- Python 3.8+
- OpenSlide Windows binaries

### Cài đặt OpenSlide trên Windows
1. Tải OpenSlide Windows binaries từ: https://openslide.org/download/
2. Giải nén và thêm vào PATH, hoặc:
   - Giải nén vào thư mục (ví dụ: `C:\OpenSlide`)
   - Thêm `C:\OpenSlide\bin` vào PATH

## 🚀 Cài đặt

### 1. Clone/Navigate to project
```bash
cd pathology/wsi_app
```

### 2. Tạo virtual environment (khuyến nghị)
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 3. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

**Lưu ý**: 
- Nếu gặp lỗi với `openslide-python`, đảm bảo đã cài OpenSlide binaries
- Nếu gặp lỗi với `tensorflow`, có thể cần cài `tensorflow-cpu` thay vì `tensorflow`

### 4. Tải pretrained model StarDist
Model sẽ tự động tải khi chạy lần đầu. Đảm bảo có kết nối internet.

## 🎮 Sử dụng

### 1. Chạy ứng dụng
```bash
python app.py
```

Server sẽ chạy tại: `http://localhost:5000`

### 2. Upload WSI
- Click vào "Chọn file WSI" hoặc kéo thả file vào vùng upload
- Đợi file được upload và xử lý

### 3. Xem và điều hướng
- Dùng chuột để kéo/zoom ảnh
- Sử dụng scroll wheel để zoom in/out

### 4. Chọn vùng với Lasso
- Click nút "Lasso" trong panel Tools
- Click và kéo chuột để vẽ vùng chọn tự do
- Nhả chuột hoặc double-click để kết thúc

### 5. Chạy Segmentation
- Click nút "Segment & Count" màu xanh lá
- Đợi model xử lý (có thể mất vài giây đến vài chục giây tùy kích thước)
- Kết quả sẽ hiển thị:
  - Số lượng nhân tế bào
  - Overlay màu xanh lá nhạt trên vùng đã phân đoạn

### 6. Clear và chọn vùng mới
- Click nút "Clear" để xóa vùng chọn và kết quả
- Chọn vùng mới và segment lại

## 📁 Cấu trúc thư mục

```
wsi_app/
├── app.py                 # Flask backend
├── requirements.txt       # Python dependencies
├── README.md             # Documentation
├── templates/
│   └── index.html        # Frontend HTML
├── static/
│   ├── css/
│   │   └── style.css     # Styles
│   └── js/
│       └── app.js        # Frontend logic
├── uploads/              # Uploaded WSI files (auto-created)
└── temp/                 # Temporary files (auto-created)
```

## 🔧 Configuration

### Thay đổi port
Trong `app.py`, dòng cuối cùng:
```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

### Thay đổi max file size
Trong `app.py`:
```python
app.config['MAX_CONTENT_LENGTH'] = 5000 * 1024 * 1024  # 5GB
```

### Thay đổi model segmentation
Trong `app.py`, hàm `load_stardist_model()`:
```python
model = StarDist2D.from_pretrained('2D_versatile_he')  # H&E staining
# hoặc
model = StarDist2D.from_pretrained('2D_versatile_fluo')  # Fluorescence
```

## 🐛 Troubleshooting

### Lỗi: "OpenSlide library not found"
- Đảm bảo đã cài OpenSlide binaries và thêm vào PATH
- Restart terminal/IDE sau khi thay đổi PATH

### Lỗi: "StarDist model download failed"
- Kiểm tra kết nối internet
- Model sẽ được tải về `~/.keras/models/`

### Upload file lớn bị timeout
- Tăng timeout trong OpenSeadragon config (trong `app.js`)
- Tăng `MAX_CONTENT_LENGTH` trong Flask config

### Segmentation chậm
- Chọn vùng nhỏ hơn (< 1000x1000 pixels)
- Xem xét sử dụng GPU (cài `tensorflow-gpu`)

## 🎯 Model Information

**StarDist (Star-convex Polyhedra Instance Segmentation)**
- Paper: https://arxiv.org/abs/1806.03535
- Pretrained model: `2D_versatile_he` (H&E histology images)
- Thông số:
  - `prob_thresh=0.5`: Ngưỡng xác suất
  - `nms_thresh=0.4`: Non-maximum suppression

## 📝 Notes

- File WSI được lưu tạm trong thư mục `uploads/`
- File sẽ được xóa khi đóng ứng dụng (có thể customize)
- Overlay được tạo động và không lưu vào disk
- Canvas Lasso sử dụng tọa độ viewport, được convert sang image coordinates

## 🔐 Security

**Lưu ý**: Ứng dụng này được thiết kế cho môi trường local/development:
- Không có authentication
- Không có rate limiting
- File upload không có validation chi tiết
- Secret key cần thay đổi trong production

## 📚 References

- [OpenSlide](https://openslide.org/)
- [StarDist](https://github.com/stardist/stardist)
- [OpenSeadragon](https://openseadragon.github.io/)
- [Flask](https://flask.palletsprojects.com/)

## 👨‍💻 Development

### Debug mode
App chạy ở debug mode mặc định. Để tắt:
```python
app.run(debug=False, ...)
```

### Logging
Check console output để xem logs từ backend và browser console cho frontend.

## 📄 License

Ứng dụng này sử dụng các thư viện open-source. Vui lòng xem license của từng thư viện.

---

**Developed with ❤️ for Digital Pathology**

