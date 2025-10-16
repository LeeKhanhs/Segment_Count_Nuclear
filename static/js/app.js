// ============================================================================
// WSI Viewer Application - Main JavaScript
// ============================================================================

class WSIViewer {
    constructor() {
        this.viewer = null;
        this.slideId = null;
        this.currentTool = 'pan';
        this.lassoPoints = [];
        this.isDrawing = false;
        this.canvas = null;
        this.ctx = null;
        this.selectionBounds = null;
        this.overlayImage = null;
        
        this.init();
    }
    
    init() {
        console.log('🚀 Initializing WSI Viewer...');
        this.setupCanvas();
        this.setupEventListeners();
        this.setupDragDrop();
    }
    
    // ========================================================================
    // Canvas Setup for Lasso Tool
    // ========================================================================
    
    setupCanvas() {
        this.canvas = document.getElementById('lassoCanvas');
        this.ctx = this.canvas.getContext('2d');
        
        // Set canvas size
        const viewerContainer = document.querySelector('.viewer-container');
        this.canvas.width = viewerContainer.clientWidth;
        this.canvas.height = viewerContainer.clientHeight;
        
        // Handle window resize
        window.addEventListener('resize', () => {
            this.canvas.width = viewerContainer.clientWidth;
            this.canvas.height = viewerContainer.clientHeight;
            this.redrawLasso();
        });
    }
    
    // ========================================================================
    // Event Listeners
    // ========================================================================
    
    setupEventListeners() {
        // File input
        document.getElementById('fileInput').addEventListener('change', (e) => {
            this.handleFileSelect(e.target.files[0]);
        });
        
        // Tool buttons
        document.getElementById('panBtn').addEventListener('click', () => {
            this.setTool('pan');
        });
        
        document.getElementById('lassoBtn').addEventListener('click', () => {
            this.setTool('lasso');
        });
        
        document.getElementById('clearBtn').addEventListener('click', () => {
            this.clearSelection();
        });
        
        // Segment button
        document.getElementById('segmentBtn').addEventListener('click', () => {
            this.runSegmentation();
        });
        
        // Canvas events for lasso
        this.canvas.addEventListener('mousedown', (e) => this.onMouseDown(e));
        this.canvas.addEventListener('mousemove', (e) => this.onMouseMove(e));
        this.canvas.addEventListener('mouseup', (e) => this.onMouseUp(e));
        this.canvas.addEventListener('dblclick', (e) => this.onDoubleClick(e));
    }
    
    // ========================================================================
    // Drag & Drop
    // ========================================================================
    
    setupDragDrop() {
        const uploadArea = document.getElementById('uploadArea');
        
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            
            const file = e.dataTransfer.files[0];
            if (file) {
                this.handleFileSelect(file);
            }
        });
    }
    
    // ========================================================================
    // File Upload
    // ========================================================================
    
    async handleFileSelect(file) {
        if (!file) return;
        
        this.showLoading(true);
        this.showNotification('Đang upload file...', 'info');
        
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.slideId = data.slide_id;
                this.displayFileInfo(data);
                this.initViewer(data);
                this.showNotification('✓ Upload thành công!', 'success');
            } else {
                throw new Error(data.error || 'Upload failed');
            }
        } catch (error) {
            console.error('Upload error:', error);
            this.showNotification('❌ Lỗi upload: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }
    
    displayFileInfo(data) {
        document.getElementById('fileName').textContent = data.filename;
        document.getElementById('fileDimensions').textContent = 
            `${data.dimensions[0]} × ${data.dimensions[1]} px`;
        document.getElementById('fileLevels').textContent = data.level_count;
        document.getElementById('fileInfo').style.display = 'block';
        
        // Hide placeholder
        document.querySelector('.viewer-placeholder').style.display = 'none';
    }
    
    // ========================================================================
    // OpenSeadragon Viewer
    // ========================================================================
    
    async initViewer(data) {
        // Destroy existing viewer
        if (this.viewer) {
            this.viewer.destroy();
        }
        
        // Fetch slide info from backend
        try {
            const response = await fetch(`/slide/${this.slideId}/info`);
            const slideInfo = await response.json();
            
            console.log('Slide info:', slideInfo);
            
            // Create custom tile source compatible with OpenSeadragon
            const tileSource = {
                height: slideInfo.dimensions[1],
                width: slideInfo.dimensions[0],
                tileSize: slideInfo.tile_size,
                tileOverlap: slideInfo.overlap,
                minLevel: 0,
                maxLevel: slideInfo.level_count - 1,
                getTileUrl: (level, x, y) => {
                    return `/slide/${this.slideId}/tile/${level}/${x}/${y}`;
                }
            };
            
            console.log('Tile source config:', tileSource);
            
            // Initialize OpenSeadragon
            this.viewer = OpenSeadragon({
                id: 'viewer',
                prefixUrl: 'https://cdn.jsdelivr.net/npm/openseadragon@4.1.0/build/openseadragon/images/',
                tileSources: tileSource,
                showNavigationControl: true,
                showNavigator: true,
                navigatorPosition: 'TOP_RIGHT',
                animationTime: 0.5,
                blendTime: 0.1,
                constrainDuringPan: true,
                maxZoomPixelRatio: 2,
                minZoomLevel: 0.5,
                visibilityRatio: 1,
                zoomPerScroll: 1.2,
                timeout: 120000,
                debugMode: false,
            });
            
            // Disable viewer mouse tracking when using lasso
            this.viewer.addHandler('canvas-click', (event) => {
                if (this.currentTool === 'lasso') {
                    event.preventDefaultAction = true;
                }
            });
            
            this.viewer.addHandler('canvas-drag', (event) => {
                if (this.currentTool === 'lasso') {
                    event.preventDefaultAction = true;
                }
            });
            
            console.log('✓ OpenSeadragon viewer initialized');
            
        } catch (error) {
            console.error('Failed to initialize viewer:', error);
            this.showNotification('Lỗi khởi tạo viewer: ' + error.message, 'error');
            return;
        }
    }
    
    // ========================================================================
    // Tool Management
    // ========================================================================
    
    setTool(tool) {
        this.currentTool = tool;
        
        // Update button states
        document.querySelectorAll('.tool-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        
        if (tool === 'pan') {
            document.getElementById('panBtn').classList.add('active');
            document.getElementById('toolStatus').textContent = 'Công cụ: Pan (Di chuyển)';
            this.canvas.classList.remove('active');
            if (this.viewer) {
                this.viewer.setMouseNavEnabled(true);
            }
        } else if (tool === 'lasso') {
            document.getElementById('lassoBtn').classList.add('active');
            document.getElementById('toolStatus').textContent = 'Công cụ: Lasso (Chọn vùng)';
            this.canvas.classList.add('active');
            if (this.viewer) {
                this.viewer.setMouseNavEnabled(false);
            }
        }
    }
    
    // ========================================================================
    // Lasso Drawing
    // ========================================================================
    
    onMouseDown(e) {
        if (this.currentTool !== 'lasso' || !this.viewer) return;
        
        const rect = this.canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        
        this.isDrawing = true;
        this.lassoPoints = [{x, y}];
    }
    
    onMouseMove(e) {
        if (!this.isDrawing || this.currentTool !== 'lasso') return;
        
        const rect = this.canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        
        this.lassoPoints.push({x, y});
        this.drawLasso();
    }
    
    onMouseUp(e) {
        if (!this.isDrawing || this.currentTool !== 'lasso') return;
        
        this.isDrawing = false;
        
        if (this.lassoPoints.length > 2) {
            // Close the path
            this.lassoPoints.push(this.lassoPoints[0]);
            this.drawLasso(true);
            this.calculateSelectionBounds();
            
            // Enable segment button
            document.getElementById('segmentBtn').disabled = false;
            document.getElementById('segmentStatus').textContent = 
                '✓ Vùng đã được chọn. Nhấn Segment để bắt đầu.';
            document.getElementById('segmentStatus').style.background = '#d4edda';
            document.getElementById('segmentStatus').style.borderColor = '#28a745';
            document.getElementById('segmentStatus').style.color = '#155724';
        }
    }
    
    onDoubleClick(e) {
        if (this.currentTool !== 'lasso') return;
        
        this.isDrawing = false;
        if (this.lassoPoints.length > 2) {
            this.lassoPoints.push(this.lassoPoints[0]);
            this.drawLasso(true);
            this.calculateSelectionBounds();
        }
    }
    
    drawLasso(closed = false) {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        if (this.lassoPoints.length < 2) return;
        
        this.ctx.beginPath();
        this.ctx.moveTo(this.lassoPoints[0].x, this.lassoPoints[0].y);
        
        for (let i = 1; i < this.lassoPoints.length; i++) {
            this.ctx.lineTo(this.lassoPoints[i].x, this.lassoPoints[i].y);
        }
        
        if (closed) {
            this.ctx.closePath();
            this.ctx.fillStyle = 'rgba(102, 126, 234, 0.2)';
            this.ctx.fill();
        }
        
        this.ctx.strokeStyle = '#667eea';
        this.ctx.lineWidth = 3;
        this.ctx.stroke();
    }
    
    redrawLasso() {
        if (this.lassoPoints.length > 0) {
            this.drawLasso(true);
        }
    }
    
    calculateSelectionBounds() {
        if (this.lassoPoints.length === 0) return;
        
        let minX = Infinity, minY = Infinity;
        let maxX = -Infinity, maxY = -Infinity;
        
        this.lassoPoints.forEach(point => {
            minX = Math.min(minX, point.x);
            minY = Math.min(minY, point.y);
            maxX = Math.max(maxX, point.x);
            maxY = Math.max(maxY, point.y);
        });
        
        // Convert canvas coordinates to image coordinates
        const viewportPoint1 = this.viewer.viewport.pointFromPixel(
            new OpenSeadragon.Point(minX, minY)
        );
        const viewportPoint2 = this.viewer.viewport.pointFromPixel(
            new OpenSeadragon.Point(maxX, maxY)
        );
        
        const imagePoint1 = this.viewer.viewport.viewportToImageCoordinates(viewportPoint1);
        const imagePoint2 = this.viewer.viewport.viewportToImageCoordinates(viewportPoint2);
        
        this.selectionBounds = {
            x: Math.floor(imagePoint1.x),
            y: Math.floor(imagePoint1.y),
            width: Math.floor(imagePoint2.x - imagePoint1.x),
            height: Math.floor(imagePoint2.y - imagePoint1.y)
        };
        
        console.log('Selection bounds:', this.selectionBounds);
    }
    
    clearSelection() {
        this.lassoPoints = [];
        this.selectionBounds = null;
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Remove overlay if exists
        if (this.overlayImage) {
            this.viewer.removeOverlay(this.overlayImage);
            this.overlayImage = null;
        }
        
        // Reset segment button
        document.getElementById('segmentBtn').disabled = true;
        document.getElementById('segmentStatus').textContent = 
            'Vui lòng chọn vùng cần phân đoạn';
        document.getElementById('segmentStatus').style.background = '#fff3cd';
        document.getElementById('segmentStatus').style.borderColor = '#ffc107';
        document.getElementById('segmentStatus').style.color = '#856404';
        
        // Hide results
        document.getElementById('resultPanel').style.display = 'none';
        
        this.showNotification('Đã xóa vùng chọn', 'info');
    }
    
    // ========================================================================
    // Segmentation
    // ========================================================================
    
    async runSegmentation() {
        if (!this.selectionBounds || !this.slideId) {
            this.showNotification('Vui lòng chọn vùng trước khi segment', 'error');
            return;
        }
        
        this.showLoading(true);
        this.showNotification('Đang chạy segmentation...', 'info');
        
        // Convert lasso points to image coordinates
        const polygonImageCoords = this.lassoPoints.map(point => {
            const viewportPoint = this.viewer.viewport.pointFromPixel(
                new OpenSeadragon.Point(point.x, point.y)
            );
            const imagePoint = this.viewer.viewport.viewportToImageCoordinates(viewportPoint);
            return [Math.floor(imagePoint.x), Math.floor(imagePoint.y)];
        });
        
        const requestData = {
            slide_id: this.slideId,
            x: this.selectionBounds.x,
            y: this.selectionBounds.y,
            width: this.selectionBounds.width,
            height: this.selectionBounds.height,
            polygon: polygonImageCoords
        };
        
        try {
            const response = await fetch('/segment', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestData)
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.displayResults(data);
                this.addOverlay(data);
                this.showNotification('✓ Segmentation hoàn thành!', 'success');
            } else {
                throw new Error(data.error || 'Segmentation failed');
            }
        } catch (error) {
            console.error('Segmentation error:', error);
            this.showNotification('❌ Lỗi segmentation: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }
    
    displayResults(data) {
        document.getElementById('nucleiCount').textContent = data.num_nuclei.toLocaleString();
        document.getElementById('regionInfo').textContent = 
            `${data.region.width} × ${data.region.height} px`;
        document.getElementById('resultPanel').style.display = 'block';
        
        console.log('✓ Segmentation results:', data);
    }
    
    addOverlay(data) {
        // Remove previous overlay if exists
        if (this.overlayImage) {
            this.viewer.removeOverlay(this.overlayImage);
        }
        
        // Create overlay element
        const overlayDiv = document.createElement('div');
        overlayDiv.id = 'segmentationOverlay';
        overlayDiv.style.width = '100%';
        overlayDiv.style.height = '100%';
        overlayDiv.style.backgroundImage = `url(${data.overlay})`;
        overlayDiv.style.backgroundSize = 'contain';
        overlayDiv.style.backgroundRepeat = 'no-repeat';
        overlayDiv.style.opacity = '0.7';
        
        // Calculate overlay position in viewport coordinates
        const imagePoint1 = new OpenSeadragon.Point(
            data.region.x,
            data.region.y
        );
        const imagePoint2 = new OpenSeadragon.Point(
            data.region.x + data.region.width,
            data.region.y + data.region.height
        );
        
        const viewportRect = this.viewer.viewport.imageToViewportRectangle(
            imagePoint1.x,
            imagePoint1.y,
            data.region.width,
            data.region.height
        );
        
        // Add overlay to viewer
        this.viewer.addOverlay({
            element: overlayDiv,
            location: viewportRect
        });
        
        this.overlayImage = overlayDiv;
        
        console.log('✓ Overlay added to viewer');
    }
    
    // ========================================================================
    // UI Helpers
    // ========================================================================
    
    showLoading(show) {
        document.getElementById('loadingOverlay').style.display = 
            show ? 'flex' : 'none';
    }
    
    showNotification(message, type = 'info') {
        // Remove existing notification
        const existing = document.querySelector('.notification');
        if (existing) {
            existing.remove();
        }
        
        // Create new notification
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        document.body.appendChild(notification);
        
        // Auto remove after 3 seconds
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
}

// ============================================================================
// Initialize Application
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('🔬 WSI Viewer Application Starting...');
    const app = new WSIViewer();
    window.wsiApp = app; // Make it globally accessible for debugging
});

