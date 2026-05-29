import cv2
import threading
import time

# Global variables for camera
camera = None
camera_lock = threading.Lock()
camera_initialized = False

def init_camera_fast():
    """FAST CAMERA INITIALIZATION with multiple fallbacks"""
    global camera, camera_initialized
    
    if camera_initialized and camera and camera.isOpened():
        return True
        
    try:
        # Release existing camera if any
        if camera is not None:
            camera.release()
            time.sleep(0.5)
        
        print("🚀 FAST CAMERA INITIALIZATION...")
        
        # Try different camera indices quickly
        camera_indices = [0, 1, 2, 3]  # Common camera indices
        
        for cam_index in camera_indices:
            try:
                print(f"   Trying camera index {cam_index}...")
                camera = cv2.VideoCapture(cam_index)
                
                # Quick test - try to read a frame
                for attempt in range(3):  # Try 3 times quickly
                    success, frame = camera.read()
                    if success and frame is not None:
                        # Set optimized camera properties
                        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                        camera.set(cv2.CAP_PROP_FPS, 25)
                        camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer for faster response
                        camera.set(cv2.CAP_PROP_AUTOFOCUS, 1)
                        camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)
                        
                        print(f"✅ Camera {cam_index} initialized successfully!")
                        camera_initialized = True
                        return True
                    time.sleep(0.1)
                
                # If we got here, camera didn't work
                camera.release()
                
            except Exception as e:
                print(f"   Camera {cam_index} failed: {e}")
                continue
        
        print("❌ No working camera found")
        return False
        
    except Exception as e:
        print(f"❌ Camera initialization error: {e}")
        return False

def generate_frames():
    """FAST FRAME GENERATION with optimized camera settings"""
    global camera
    while True:
        with camera_lock:
            if camera and camera.isOpened():
                success, frame = camera.read()
                if success:
                    # Optimize frame processing
                    ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])  # Reduced quality for speed
                    if ret:
                        frame_bytes = buffer.tobytes()
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                else:
                    break
            else:
                break
        time.sleep(0.04)  # Slightly increased delay for stability

def stop_camera():
    """Stop and release camera"""
    global camera, camera_initialized
    with camera_lock:
        if camera and camera.isOpened():
            camera.release()
            camera = None
            camera_initialized = False
            print("📷 Camera stopped and released")