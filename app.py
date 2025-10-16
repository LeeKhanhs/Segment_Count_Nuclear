# -*- coding: utf-8 -*-
"""
WSI Viewer & Nuclear Segmentation Web Application
Ứng dụng web xem và phân đoạn nhân tế bào trên Whole Slide Image
"""

import os
import sys
import io
import json
import uuid
import base64

# Fix OpenSlide DLL path for Windows
if sys.platform == 'win32':
    try:
        # Try to find openslide-bin package
        import openslide_bin
        dll_path = os.path.dirname(openslide_bin.__file__)
        if hasattr(os, 'add_dll_directory'):
            # Python 3.8+
            os.add_dll_directory(dll_path)
        else:
            # Python 3.7 and below
            os.environ['PATH'] = dll_path + os.pathsep + os.environ.get('PATH', '')
        print(f"✓ OpenSlide DLL path added: {dll_path}")
    except ImportError:
        print("⚠ openslide-bin not found. Please install: pip install openslide-bin")

from flask import Flask, render_template, request, jsonify, send_file, session
from flask_cors import CORS
from werkzeug.utils import secure_filename
import openslide
from openslide import OpenSlide
from openslide.deepzoom import DeepZoomGenerator
import numpy as np
from PIL import Image
import cv2

# Stardist imports
try:
    from stardist.models import StarDist2D
    from csbdeep.utils import normalize
    STARDIST_AVAILABLE = True
    print("✓ StarDist model available")
except ImportError:
    STARDIST_AVAILABLE = False
    print("⚠ StarDist not available. Install with: pip install stardist csbdeep tensorflow")

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['TEMP_FOLDER'] = 'temp'
app.config['MAX_CONTENT_LENGTH'] = 5000 * 1024 * 1024  # 5GB max file size
CORS(app)

# Allowed extensions
ALLOWED_EXTENSIONS = {'ndpi', 'svs', 'tif', 'tiff', 'vms', 'vmu', 'scn', 'mrxs', 'bif'}

# Global variables
slide_cache = {}  # Cache for opened slides
model = None  # StarDist model


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def load_stardist_model():
    """Load StarDist pretrained model"""
    global model
    if model is None and STARDIST_AVAILABLE:
        try:
            print("Loading StarDist model...")
            model = StarDist2D.from_pretrained('2D_versatile_he')
            print("✓ Loaded: StarDist 2D_versatile_he (H&E)")
        except:
            try:
                model = StarDist2D.from_pretrained('2D_versatile_fluo')
                print("✓ Loaded: StarDist 2D_versatile_fluo")
            except Exception as e:
                print(f"❌ Failed to load StarDist: {e}")
                model = None
    return model


def get_slide(slide_id):
    """Get cached slide or open new one"""
    if slide_id in slide_cache:
        return slide_cache[slide_id]
    return None


def segment_nuclei(image_array):
    """
    Segment nuclei using StarDist model
    Args:
        image_array: numpy array (H, W, 3) RGB image
    Returns:
        labels: instance segmentation mask
        num_nuclei: number of detected nuclei
    """
    model = load_stardist_model()
    
    if model is None:
        raise ValueError("StarDist model not available")
    
    # Normalize image
    img_normalized = normalize(image_array, 1, 99.8)
    
    # Predict
    # prob_thresh: Ngưỡng xác suất cao hơn = ít false positives hơn
    # nms_thresh: Non-maximum suppression để merge overlapping detections
    labels, details = model.predict_instances(
        img_normalized,
        prob_thresh=0.65,  # Tăng từ 0.5 lên 0.65 để strict hơn
        nms_thresh=0.3     # Giảm từ 0.4 xuống 0.3 để merge tốt hơn
    )
    
    # Count nuclei properly - only count non-zero labels
    unique_labels = np.unique(labels)
    unique_labels = unique_labels[unique_labels > 0]  # Exclude background (0)
    num_nuclei = len(unique_labels)
    
    return labels, num_nuclei


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """Upload WSI file"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        # Generate unique ID for this slide
        slide_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        
        # Save file
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{slide_id}_{filename}")
        file.save(filepath)
        
        try:
            # Open slide
            slide = OpenSlide(filepath)
            
            # Get slide properties
            dimensions = slide.dimensions
            level_count = slide.level_count
            level_dimensions = slide.level_dimensions
            
            # Cache slide
            slide_cache[slide_id] = {
                'slide': slide,
                'filepath': filepath,
                'filename': filename
            }
            
            # Store slide_id in session
            session['current_slide_id'] = slide_id
            
            return jsonify({
                'success': True,
                'slide_id': slide_id,
                'filename': filename,
                'dimensions': dimensions,
                'level_count': level_count,
                'level_dimensions': level_dimensions,
                'mpp': slide.properties.get(openslide.PROPERTY_NAME_MPP_X, 'N/A')
            })
            
        except Exception as e:
            # Cleanup on error
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': f'Failed to open slide: {str(e)}'}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400


@app.route('/slide/<slide_id>/info')
def get_slide_info(slide_id):
    """Get slide info for OpenSeadragon"""
    try:
        slide_data = get_slide(slide_id)
        
        if slide_data is None:
            print(f"❌ Slide not found: {slide_id}")
            return jsonify({'error': 'Slide not found'}), 404
        
        # Get or create DeepZoom generator
        TILE_SIZE = 254
        OVERLAP = 1
        
        if 'dz' not in slide_data:
            slide = slide_data['slide']
            dz = DeepZoomGenerator(slide, tile_size=TILE_SIZE, overlap=OVERLAP, limit_bounds=False)
            slide_data['dz'] = dz
            slide_data['dz_tile_size'] = TILE_SIZE
            slide_data['dz_overlap'] = OVERLAP
            print(f"✓ Created DeepZoom for slide: {slide_id}")
        
        dz = slide_data['dz']
        
        # Return info
        info = {
            'tile_size': slide_data.get('dz_tile_size', TILE_SIZE),
            'overlap': slide_data.get('dz_overlap', OVERLAP),
            'level_count': dz.level_count,
            'dimensions': dz.level_dimensions[-1],  # Highest resolution
            'level_dimensions': list(dz.level_dimensions)  # Convert to list for JSON
        }
        
        print(f"✓ Slide info: {info['dimensions']}, levels={info['level_count']}")
        return jsonify(info)
        
    except Exception as e:
        import traceback
        print(f"❌ Error in get_slide_info: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/slide/<slide_id>/tile/<int:level>/<int:col>/<int:row>')
def get_tile(slide_id, level, col, row):
    """Get tile from WSI using DeepZoom"""
    try:
        slide_data = get_slide(slide_id)
        
        if slide_data is None:
            print(f"❌ Tile request - Slide not found: {slide_id}")
            return jsonify({'error': 'Slide not found'}), 404
        
        # Get or create DeepZoom generator
        TILE_SIZE = 254
        OVERLAP = 1
        
        if 'dz' not in slide_data:
            slide = slide_data['slide']
            dz = DeepZoomGenerator(slide, tile_size=TILE_SIZE, overlap=OVERLAP, limit_bounds=False)
            slide_data['dz'] = dz
            slide_data['dz_tile_size'] = TILE_SIZE
            slide_data['dz_overlap'] = OVERLAP
        
        dz = slide_data['dz']
        
        # Get tile
        tile = dz.get_tile(level, (col, row))
        
        # Convert to bytes
        buf = io.BytesIO()
        tile.save(buf, format='JPEG', quality=90)
        buf.seek(0)
        
        return send_file(buf, mimetype='image/jpeg')
    
    except Exception as e:
        print(f"❌ Error getting tile [{level}/{col}_{row}]: {e}")
        import traceback
        traceback.print_exc()
        
        # Return a blank tile instead of error
        tile_size = slide_data.get('dz_tile_size', 254) if slide_data else 254
        blank = Image.new('RGB', (tile_size, tile_size), color='white')
        buf = io.BytesIO()
        blank.save(buf, format='JPEG')
        buf.seek(0)
        return send_file(buf, mimetype='image/jpeg')


@app.route('/thumbnail/<slide_id>')
def get_thumbnail(slide_id):
    """Get thumbnail of WSI"""
    slide_data = get_slide(slide_id)
    
    if slide_data is None:
        return jsonify({'error': 'Slide not found'}), 404
    
    slide = slide_data['slide']
    
    try:
        # Get thumbnail
        thumbnail = slide.get_thumbnail((1024, 1024))
        
        # Convert to bytes
        buf = io.BytesIO()
        thumbnail.save(buf, format='JPEG', quality=85)
        buf.seek(0)
        
        return send_file(buf, mimetype='image/jpeg')
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/segment', methods=['POST'])
def segment_region():
    """
    Segment nuclei in selected region
    Expected JSON:
    {
        "slide_id": "...",
        "x": 1000,
        "y": 2000,
        "width": 512,
        "height": 512,
        "polygon": [[x1,y1], [x2,y2], ...]  # Lasso polygon coordinates
    }
    """
    data = request.json
    
    slide_id = data.get('slide_id')
    x = int(data.get('x', 0))
    y = int(data.get('y', 0))
    width = int(data.get('width', 512))
    height = int(data.get('height', 512))
    polygon = data.get('polygon', [])  # Lasso selection polygon
    
    slide_data = get_slide(slide_id)
    
    if slide_data is None:
        return jsonify({'error': 'Slide not found'}), 404
    
    if not STARDIST_AVAILABLE:
        return jsonify({'error': 'StarDist model not available'}), 500
    
    try:
        slide = slide_data['slide']
        
        # Read region from WSI
        region = slide.read_region((x, y), 0, (width, height))
        region_rgb = region.convert('RGB')
        region_array = np.array(region_rgb)
        
        # Create mask from polygon if provided
        if polygon and len(polygon) > 2:
            mask = np.zeros((height, width), dtype=np.uint8)
            polygon_array = np.array(polygon, dtype=np.int32)
            # Adjust polygon coordinates relative to region
            polygon_array[:, 0] -= x
            polygon_array[:, 1] -= y
            cv2.fillPoly(mask, [polygon_array], 255)
        else:
            # No polygon, use entire region
            mask = np.ones((height, width), dtype=np.uint8) * 255
        
        # Apply mask to image
        masked_image = region_array.copy()
        for c in range(3):
            masked_image[:, :, c] = masked_image[:, :, c] * (mask / 255.0)
        
        # Segment nuclei
        labels, num_nuclei = segment_nuclei(masked_image)
        
        print(f"📊 Initial segmentation: {num_nuclei} nuclei detected")
        
        # Apply original mask to labels (only keep nuclei in selected region)
        labels_masked = labels * (mask > 0)
        
        # Filter nuclei by size - only keep large nuclei
        MIN_NUCLEUS_AREA = 100  # pixels - điều chỉnh giá trị này nếu cần
        
        unique_labels = np.unique(labels_masked)
        unique_labels = unique_labels[unique_labels > 0]  # Exclude background
        
        print(f"   Found {len(unique_labels)} candidate nuclei")
        print(f"   Filtering nuclei with area >= {MIN_NUCLEUS_AREA} pixels...")
        
        # Count pixels for each nucleus and filter
        valid_nuclei = []
        nuclei_sizes = []
        
        for label_id in unique_labels:
            nucleus_area = np.sum(labels_masked == label_id)
            nuclei_sizes.append(nucleus_area)
            
            if nucleus_area >= MIN_NUCLEUS_AREA:
                valid_nuclei.append(label_id)
        
        # Create filtered labels (only keep large nuclei)
        labels_filtered = np.zeros_like(labels_masked)
        for label_id in valid_nuclei:
            labels_filtered[labels_masked == label_id] = label_id
        
        num_nuclei_masked = len(valid_nuclei)
        
        # Statistics
        if nuclei_sizes:
            nuclei_sizes = np.array(nuclei_sizes)
            print(f"✓ Final count: {num_nuclei_masked} large nuclei")
            print(f"   Nucleus sizes - Min: {nuclei_sizes.min()}, Max: {nuclei_sizes.max()}, Mean: {nuclei_sizes.mean():.1f}")
            print(f"   Filtered out: {len(unique_labels) - num_nuclei_masked} small/noise detections")
        
        # Use filtered labels for visualization
        labels_masked = labels_filtered
        
        # Create overlay (light green)
        overlay = region_array.copy()
        segmentation_mask = (labels_masked > 0).astype(np.uint8) * 255
        
        # Create light green overlay
        overlay_colored = np.zeros_like(region_array)
        overlay_colored[:, :, 1] = segmentation_mask  # Green channel
        
        # Blend
        overlay_blended = cv2.addWeighted(overlay, 0.7, overlay_colored, 0.3, 0)
        
        # Convert overlay to base64
        overlay_pil = Image.fromarray(overlay_blended)
        buf = io.BytesIO()
        overlay_pil.save(buf, format='PNG')
        overlay_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        
        # Convert segmentation mask to base64
        mask_pil = Image.fromarray(segmentation_mask)
        buf_mask = io.BytesIO()
        mask_pil.save(buf_mask, format='PNG')
        mask_base64 = base64.b64encode(buf_mask.getvalue()).decode('utf-8')
        
        return jsonify({
            'success': True,
            'num_nuclei': int(num_nuclei_masked),
            'overlay': f'data:image/png;base64,{overlay_base64}',
            'mask': f'data:image/png;base64,{mask_base64}',
            'region': {
                'x': x,
                'y': y,
                'width': width,
                'height': height
            }
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Segmentation failed: {str(e)}'}), 500


@app.route('/close/<slide_id>', methods=['POST'])
def close_slide(slide_id):
    """Close and cleanup slide"""
    slide_data = get_slide(slide_id)
    
    if slide_data:
        # Close slide
        slide_data['slide'].close()
        
        # Delete file
        if os.path.exists(slide_data['filepath']):
            os.remove(slide_data['filepath'])
        
        # Remove from cache
        del slide_cache[slide_id]
        
        return jsonify({'success': True})
    
    return jsonify({'error': 'Slide not found'}), 404


if __name__ == '__main__':
    # Create required directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['TEMP_FOLDER'], exist_ok=True)
    
    # Preload model
    print("\n" + "="*80)
    print("WSI SEGMENTATION WEB APPLICATION")
    print("="*80)
    load_stardist_model()
    
    print("\n🚀 Starting Flask server...")
    print("📱 Open browser at: http://localhost:5000")
    print("="*80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

