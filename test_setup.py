#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script để kiểm tra setup môi trường
"""

import sys
import os

def test_imports():
    """Test tất cả imports cần thiết"""
    print("="*80)
    print("KIỂM TRA MÔI TRƯỜNG - WSI VIEWER")
    print("="*80)
    print()
    
    tests = {
        'Flask': 'flask',
        'Flask-CORS': 'flask_cors',
        'OpenSlide': 'openslide',
        'NumPy': 'numpy',
        'OpenCV': 'cv2',
        'PIL/Pillow': 'PIL',
        'Werkzeug': 'werkzeug',
    }
    
    optional_tests = {
        'StarDist': 'stardist',
        'CSBDeep': 'csbdeep',
        'TensorFlow': 'tensorflow',
        'scikit-image': 'skimage',
        'scipy': 'scipy',
    }
    
    print("📦 Kiểm tra các thư viện bắt buộc:")
    print("-" * 80)
    
    all_passed = True
    for name, module in tests.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', 'N/A')
            print(f"✓ {name:20} - Version: {version}")
        except ImportError as e:
            print(f"✗ {name:20} - KHÔNG TÌM THẤY")
            print(f"  Error: {e}")
            all_passed = False
    
    print()
    print("📦 Kiểm tra các thư viện tùy chọn (cho segmentation):")
    print("-" * 80)
    
    for name, module in optional_tests.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', 'N/A')
            print(f"✓ {name:20} - Version: {version}")
        except ImportError:
            print(f"⚠ {name:20} - Chưa cài đặt (cần cho segmentation)")
    
    return all_passed


def test_openslide():
    """Test OpenSlide có hoạt động không"""
    print()
    print("="*80)
    print("KIỂM TRA OPENSLIDE")
    print("="*80)
    
    try:
        import openslide
        print(f"✓ OpenSlide version: {openslide.__version__}")
        print(f"✓ OpenSlide library version: {openslide.__library_version__}")
        return True
    except Exception as e:
        print(f"✗ Lỗi OpenSlide: {e}")
        print()
        print("Hướng dẫn cài đặt OpenSlide:")
        print("1. Tải từ: https://openslide.org/download/")
        print("2. Giải nén và thêm bin/ vào PATH")
        print("3. Hoặc copy openslide.dll vào thư mục Python")
        return False


def test_stardist():
    """Test StarDist model"""
    print()
    print("="*80)
    print("KIỂM TRA STARDIST MODEL")
    print("="*80)
    
    try:
        from stardist.models import StarDist2D
        from csbdeep.utils import normalize
        
        print("✓ StarDist imports OK")
        print("Đang thử tải pretrained model...")
        
        try:
            model = StarDist2D.from_pretrained('2D_versatile_he')
            print("✓ Model '2D_versatile_he' loaded successfully")
            print(f"  Model config: {model.config}")
            return True
        except Exception as e:
            print(f"⚠ Không tải được H&E model: {e}")
            print("  Thử model fluorescence...")
            try:
                model = StarDist2D.from_pretrained('2D_versatile_fluo')
                print("✓ Model '2D_versatile_fluo' loaded successfully")
                return True
            except Exception as e2:
                print(f"✗ Không tải được model nào: {e2}")
                return False
                
    except ImportError as e:
        print(f"✗ StarDist không được cài đặt: {e}")
        print()
        print("Cài đặt:")
        print("  pip install stardist csbdeep tensorflow")
        return False


def test_directories():
    """Kiểm tra các thư mục cần thiết"""
    print()
    print("="*80)
    print("KIỂM TRA CẤU TRÚC THƯ MỤC")
    print("="*80)
    
    required_dirs = ['templates', 'static', 'static/js', 'static/css', 'uploads', 'temp']
    
    all_exist = True
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"✓ {dir_name:20}")
        else:
            print(f"✗ {dir_name:20} - KHÔNG TỒN TẠI")
            all_exist = False
    
    if not all_exist:
        print()
        print("Tạo các thư mục thiếu:")
        for dir_name in required_dirs:
            if not os.path.exists(dir_name):
                os.makedirs(dir_name, exist_ok=True)
                print(f"  ✓ Đã tạo: {dir_name}")
    
    return all_exist


def test_files():
    """Kiểm tra các file cần thiết"""
    print()
    print("="*80)
    print("KIỂM TRA CÁC FILE QUAN TRỌNG")
    print("="*80)
    
    required_files = {
        'app.py': 'Flask backend',
        'templates/index.html': 'Frontend HTML',
        'static/js/app.js': 'JavaScript logic',
        'static/css/style.css': 'CSS styles',
        'requirements.txt': 'Dependencies'
    }
    
    all_exist = True
    for file_path, description in required_files.items():
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"✓ {file_path:30} - {size:6} bytes - {description}")
        else:
            print(f"✗ {file_path:30} - KHÔNG TỒN TẠI")
            all_exist = False
    
    return all_exist


def main():
    """Chạy tất cả tests"""
    print()
    print("🔬 BẮT ĐẦU KIỂM TRA MÔI TRƯỜNG")
    print()
    
    results = {
        'Imports': test_imports(),
        'OpenSlide': test_openslide(),
        'StarDist': test_stardist(),
        'Directories': test_directories(),
        'Files': test_files()
    }
    
    print()
    print("="*80)
    print("TÓM TẮT KẾT QUẢ")
    print("="*80)
    
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:20} : {status}")
    
    print()
    
    if all(results.values()):
        print("🎉 TẤT CẢ KIỂM TRA THÀNH CÔNG!")
        print("Bạn có thể chạy ứng dụng với: python app.py")
        return 0
    else:
        print("⚠ MỘT SỐ KIỂM TRA THẤT BẠI")
        print("Vui lòng xem chi tiết bên trên và khắc phục.")
        
        if not results['Imports'] or not results['OpenSlide']:
            print("\nCần cài đặt:")
            print("  pip install -r requirements.txt")
        
        if not results['StarDist']:
            print("\nSegmentation sẽ không hoạt động cho đến khi cài StarDist")
            print("  pip install stardist csbdeep tensorflow")
        
        return 1


if __name__ == '__main__':
    sys.exit(main())

