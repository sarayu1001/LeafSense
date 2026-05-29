from flask import Flask, render_template, request, Response
import os
import base64
import time
import random
from camera_utils import init_camera_fast, generate_frames, stop_camera
from image_analysis import advanced_plant_analyzer, analyze_camera_image
from report_generator import generate_smart_report
import atexit

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Import global variables from camera_utils
from camera_utils import camera, camera_initialized, camera_lock

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    if camera is None or not camera.isOpened():
        if not init_camera_fast():
            return "Camera not available", 500
    return Response(generate_frames(), 
                   mimetype='multipart/x-mixed-replace; boundary=frame',
                   headers={
                       'Cache-Control': 'no-cache, no-store, must-revalidate',
                       'Pragma': 'no-cache',
                       'Expires': '0'
                   })

@app.route('/stop_camera')
def stop_camera_route():
    stop_camera()
    return "Camera stopped"

@app.route('/predict', methods=['POST'])
def predict():
    print("🔬 HIGH-TECH Predict route called!")
    
    if 'file' not in request.files:
        return "No file uploaded"
    
    file = request.files['file']
    if file.filename == '':
        return "No file selected"
    
    if file:
        from werkzeug.utils import secure_filename
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        print(f"💾 File saved to: {filepath}")
        
        health_status, confidence, disease_detected, leaf_count = advanced_plant_analyzer(filepath)
        
        # Check if it's not a leaf
        if health_status == 'not_leaf':
            return render_template('not_leaf.html', filename=filename)
        
        result = generate_smart_report(health_status, confidence, disease_detected, leaf_count, filepath)
        
        print(f"✅ HIGH-TECH analysis complete: {health_status} with {confidence} confidence, {leaf_count} leaves")
        # FIX: Pass both result AND filename to the template
        return render_template('result.html', result=result, filename=filename)

@app.route('/predict_camera', methods=['POST'])
def predict_camera():
    print("📷 Camera predict route called!")
    
    if 'image_data' not in request.form:
        return "No image data"
    
    image_data = request.form['image_data']
    
    try:
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        filename = f"camera_capture_{int(time.time())}.jpg"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        with open(filepath, 'wb') as f:
            f.write(image_bytes)
        
        print(f"💾 Camera image saved to: {filepath}")
        
        health_status, confidence, disease_detected, leaf_count = analyze_camera_image(filepath)
        
        # Check if it's not a leaf
        if health_status == 'not_leaf':
            return render_template('not_leaf.html', filename=filename)
        
        result = generate_smart_report(health_status, confidence, disease_detected, leaf_count, filepath)
        
        print(f"✅ Camera analysis complete: {health_status} with {confidence} confidence, {leaf_count} leaves")
        # FIX: Pass both result AND filename to the template
        return render_template('result.html', result=result, filename=filename)
        
    except Exception as e:
        print(f"❌ Camera image processing error: {e}")
        return f"Error processing camera image: {e}"

# Cleanup function
@atexit.register
def cleanup():
    stop_camera()
    print("📷 Camera cleaned up")

if __name__ == '__main__':
    print("=" * 70)
    print("🌿 LEAFSENSE PRO - ADVANCED HIGH-TECH PLANT ANALYSIS")
    print("=" * 70)
    print("🚀 Starting ENHANCED AI SYSTEM...")
    print("📱 Open: http://localhost:5000")
    print("🔬 ADVANCED Technologies Used:")
    print("   • Multi-color space analysis (HSV, LAB, YCrCb)")
    print("   • Advanced K-means color clustering")
    print("   • Multi-scale texture and edge analysis") 
    print("   • Advanced pattern recognition algorithms")
    print("   • Intelligent health scoring system")
    print("   • ENHANCED LEAF DETECTION: 12+ algorithms for accuracy")
    print("   • MULTI-LEAF DETECTION: Analyzes multiple leaves in image")
    print("   • FAST CAMERA INITIALIZATION: Optimized for speed")
    print("   • CAMERA IMAGE OPTIMIZATION: Auto-enhancement for better analysis")
    print("🎯 PROFESSIONAL ACCURACY: Advanced algorithms for reliable results")
    print("=" * 70)
    
    app.run(debug=True, host='0.0.0.0', port=5000)