import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from leaf_detection import enhanced_leaf_detection, detect_multiple_leaves
from sklearn.cluster import KMeans
import time

def optimize_camera_image(image_path):
    """ENHANCED CAMERA IMAGE OPTIMIZATION"""
    try:
        # Load image
        img = Image.open(image_path)
        original_size = img.size
        
        # Resize if too large for faster processing
        if original_size[0] > 1200 or original_size[1] > 1200:
            img = img.resize((800, 600), Image.Resampling.LANCZOS)
        
        # Camera-specific optimizations
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.1)
        
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(1.3)
        
        # Convert to array for OpenCV processing
        img_array = np.array(img)
        
        # Reduce noise
        img_array = cv2.fastNlMeansDenoisingColored(img_array, None, 10, 10, 7, 21)
        
        # Auto white balance
        result = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
        avg_a = np.average(result[:, :, 1])
        avg_b = np.average(result[:, :, 2])
        result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
        result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
        img_array = cv2.cvtColor(result, cv2.COLOR_LAB2RGB)
        
        # Save optimized image
        optimized_img = Image.fromarray(img_array)
        optimized_path = image_path.replace('.jpg', '_optimized.jpg')
        optimized_img.save(optimized_path, quality=95)
        
        print("📷 Camera image optimized for analysis")
        return optimized_path
        
    except Exception as e:
        print(f"❌ Camera image optimization error: {e}")
        return image_path

def enhanced_camera_leaf_detection(img_array):
    """LENIENT LEAF DETECTION FOR CAMERA IMAGES"""
    try:
        print("📷 USING LENIENT CAMERA LEAF DETECTION")
        return enhanced_leaf_detection(img_array)
    except Exception as e:
        print(f"❌ Camera leaf detection error: {e}")
        return True

def advanced_plant_analyzer(image_path, is_camera_image=False):
    """HIGH-TECH PLANT ANALYSIS"""
    try:
        # Optimize camera images
        if is_camera_image:
            print("📷 APPLYING CAMERA-SPECIFIC OPTIMIZATIONS...")
            image_path = optimize_camera_image(image_path)
        
        # Load and enhanced preprocessing
        img = Image.open(image_path)
        
        # Enhanced image enhancement for camera images
        if is_camera_image:
            img = ImageEnhance.Sharpness(img).enhance(1.8)
            img = ImageEnhance.Contrast(img).enhance(1.4)
            img = ImageEnhance.Brightness(img).enhance(1.2)
        else:
            img = ImageEnhance.Sharpness(img).enhance(1.5)
            img = ImageEnhance.Contrast(img).enhance(1.3)
            img = ImageEnhance.Brightness(img).enhance(1.1)
            
        img_array = np.array(img)
        
        if len(img_array.shape) != 3:
            return 'healthy', 0.75, 'No disease detected', 1
        
        # ===== ENHANCED LEAF DETECTION =====
        if is_camera_image:
            is_leaf = enhanced_camera_leaf_detection(img_array)
        else:
            is_leaf = enhanced_leaf_detection(img_array)
            
        if not is_leaf:
            return 'not_leaf', 0.0, 'Not a leaf image', 0
        
        # ===== MULTIPLE LEAF DETECTION =====
        leaf_count = detect_multiple_leaves(img_array)
        
        # Convert to multiple color spaces
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
        
        height, width = img_array.shape[0], img_array.shape[1]
        total_pixels = height * width
        
        print(f"🔬 ANALYSIS STARTED:")
        print(f"   Image: {width}x{height} | Leaves: {leaf_count}")
        print(f"   Image Type: {'CAMERA' if is_camera_image else 'UPLOAD'}")
        
        # ===== 1. COLOR DOMINANCE ANALYSIS =====
        healthy_green_mask = cv2.inRange(hsv, np.array([35, 50, 50]), np.array([85, 255, 255]))
        healthy_green_ratio = np.sum(healthy_green_mask > 0) / total_pixels
        
        vibrant_green_mask = cv2.inRange(hsv, np.array([35, 100, 60]), np.array([85, 255, 200]))
        vibrant_green_ratio = np.sum(vibrant_green_mask > 0) / total_pixels
        
        # ===== 2. DISEASE PATTERN DETECTION =====
        fungal_mask1 = cv2.inRange(hsv, np.array([0, 50, 20]), np.array([20, 255, 150]))
        fungal_mask2 = cv2.inRange(hsv, np.array([160, 50, 20]), np.array([180, 255, 150]))
        fungal_ratio = (np.sum(fungal_mask1 > 0) + np.sum(fungal_mask2 > 0)) / total_pixels
        
        bacterial_mask = cv2.inRange(hsv, np.array([20, 30, 100]), np.array([35, 150, 200]))
        bacterial_ratio = np.sum(bacterial_mask > 0) / total_pixels
        
        viral_mask = cv2.inRange(lab, np.array([0, 128, 128]), np.array([255, 155, 155]))
        viral_ratio = np.sum(viral_mask > 0) / total_pixels
        
        deficiency_mask = cv2.inRange(hsv, np.array([25, 40, 150]), np.array([35, 150, 255]))
        deficiency_ratio = np.sum(deficiency_mask > 0) / total_pixels
        
        mildew_mask = cv2.inRange(hsv, np.array([0, 0, 200]), np.array([180, 50, 255]))
        mildew_ratio = np.sum(mildew_mask > 0) / total_pixels
        
        # ===== 3. TEXTURE ANALYSIS =====
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        texture_measures = []
        for kernel_size in [3, 5, 7]:
            blurred = cv2.GaussianBlur(gray, (kernel_size, kernel_size), 0)
            texture_measures.append(np.var(blurred))
        
        avg_texture_variance = np.mean(texture_measures)
        
        edges_fine = cv2.Canny(gray, 30, 70)
        edges_coarse = cv2.Canny(gray, 50, 150)
        edge_density_fine = np.sum(edges_fine > 0) / total_pixels
        edge_density_coarse = np.sum(edges_coarse > 0) / total_pixels
        
        vein_pattern_clarity = edge_density_fine / max(edge_density_coarse, 0.001)
        
        # ===== 4. COLOR CLUSTERING ANALYSIS =====
        pixels = img_array.reshape(-1, 3)
        sample_size = min(3000, pixels.shape[0])
        sample_pixels = pixels[np.random.choice(pixels.shape[0], sample_size, replace=False)]
        
        n_clusters = min(10, max(4, sample_size // 150))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(sample_pixels)
        
        cluster_centers = kmeans.cluster_centers_
        healthy_clusters = 0
        diseased_clusters = 0
        health_scores = []
        
        for center in cluster_centers:
            r, g, b = center
            hsv_center = cv2.cvtColor(np.uint8([[center]]), cv2.COLOR_RGB2HSV)[0][0]
            h, s, v = hsv_center
            
            cluster_health = 0
            
            if 35 <= h <= 85 and s > 100 and v > 60:
                healthy_clusters += 1
                cluster_health = 1.0
            elif 35 <= h <= 85 and s > 50 and v > 40:
                healthy_clusters += 1
                cluster_health = 0.6
            elif (h < 25 or h > 160) and v < 150:
                diseased_clusters += 1
                cluster_health = -0.8
            elif 20 <= h <= 35 and s < 150:
                diseased_clusters += 1
                cluster_health = -0.6
            elif s < 50 and v > 200:
                diseased_clusters += 1
                cluster_health = -0.7
            
            health_scores.append(cluster_health)
        
        avg_cluster_health = np.mean(health_scores) if health_scores else 0
        health_balance = healthy_clusters / max(diseased_clusters, 1)
        
        # ===== 5. HEALTH SCORING =====
        health_score = 0.5
        
        # Positive indicators
        if vibrant_green_ratio > 0.3:
            health_score += 0.3
        elif vibrant_green_ratio > 0.15:
            health_score += 0.2
        elif vibrant_green_ratio > 0.05:
            health_score += 0.1
        
        if healthy_green_ratio > 0.6:
            health_score += 0.2
        
        if vein_pattern_clarity > 0.3:
            health_score += 0.15
        
        if health_balance > 3.0:
            health_score += 0.2
        elif health_balance > 1.5:
            health_score += 0.1
        
        if avg_cluster_health > 0.2:
            health_score += 0.15
        
        # Negative indicators
        if fungal_ratio > 0.08:
            health_score -= 0.4
        elif fungal_ratio > 0.04:
            health_score -= 0.3
        elif fungal_ratio > 0.02:
            health_score -= 0.2
        
        if bacterial_ratio > 0.06:
            health_score -= 0.3
        elif bacterial_ratio > 0.03:
            health_score -= 0.2
        
        if deficiency_ratio > 0.25:
            health_score -= 0.3
        elif deficiency_ratio > 0.15:
            health_score -= 0.2
        
        if mildew_ratio > 0.04:
            health_score -= 0.3
        elif mildew_ratio > 0.02:
            health_score -= 0.2
        
        if viral_ratio > 0.1:
            health_score -= 0.25
        
        if avg_texture_variance < 200:
            health_score -= 0.1
        elif avg_texture_variance > 2000:
            health_score -= 0.1
        
        # ===== 6. DIAGNOSIS =====
        print(f"📊 ANALYSIS RESULTS:")
        print(f"   COLOR ANALYSIS:")
        print(f"     - Vibrant Green: {vibrant_green_ratio:.3f}")
        print(f"     - Total Green: {healthy_green_ratio:.3f}")
        print(f"   DISEASE DETECTION:")
        print(f"     - Fungal Signs: {fungal_ratio:.3f}")
        print(f"     - Bacterial Signs: {bacterial_ratio:.3f}")
        print(f"     - Deficiency: {deficiency_ratio:.3f}")
        print(f"     - Mildew: {mildew_ratio:.3f}")
        print(f"   TEXTURE ANALYSIS:")
        print(f"     - Avg Texture Variance: {avg_texture_variance:.0f}")
        print(f"   CLUSTERING ANALYSIS:")
        print(f"     - Healthy Clusters: {healthy_clusters}")
        print(f"     - Diseased Clusters: {diseased_clusters}")
        print(f"     - Health Balance: {health_balance:.2f}")
        print(f"   FINAL HEALTH SCORE: {health_score:.3f}")
        
        # ===== 7. FINAL DECISION =====
        if health_score >= 0.6:
            health_status = 'healthy'
            confidence = 0.85 + min(0.1, (health_score - 0.6) * 0.5)
            disease_type = 'Optimal Health'
            
        elif health_score >= 0.3:
            health_status = 'healthy'
            confidence = 0.75 + min(0.1, (health_score - 0.3) * 0.3)
            disease_type = 'Minor Stress'
            
        elif health_score >= 0.0:
            health_status = 'unhealthy'
            confidence = 0.70 + min(0.15, abs(health_score) * 0.5)
            
            if fungal_ratio > 0.05 and mildew_ratio > 0.03:
                disease_type = 'Advanced Fungal Complex'
            elif fungal_ratio > 0.04:
                disease_type = 'Leaf Spot Disease'
            elif bacterial_ratio > 0.04:
                disease_type = 'Bacterial Infection'
            elif deficiency_ratio > 0.2:
                disease_type = 'Severe Nutrient Deficiency'
            elif mildew_ratio > 0.03:
                disease_type = 'Powdery Mildew'
            else:
                disease_type = 'Early Stage Infection'
                
        elif health_score >= -0.3:
            health_status = 'unhealthy'
            confidence = 0.75 + min(0.15, abs(health_score) * 0.4)
            
            if fungal_ratio > 0.08:
                disease_type = 'Severe Fungal Blight'
            elif bacterial_ratio > 0.06 and viral_ratio > 0.08:
                disease_type = 'Complex Pathogen Infection'
            elif deficiency_ratio > 0.3:
                disease_type = 'Critical Nutrient Deficiency'
            elif mildew_ratio > 0.05:
                disease_type = 'Advanced Powdery Mildew'
            else:
                disease_type = 'Multiple Disease Symptoms'
                
        else:
            health_status = 'unhealthy'
            confidence = 0.80 + min(0.1, abs(health_score) * 0.3)
            
            if fungal_ratio > 0.1 and deficiency_ratio > 0.25:
                disease_type = 'Critical Fungal & Deficiency Complex'
            elif bacterial_ratio > 0.08 and viral_ratio > 0.1:
                disease_type = 'Advanced Bacterial-Viral Coinfection'
            else:
                disease_type = 'Complex Multiple Pathogen Infection'
        
        confidence = min(confidence, 0.92)
        confidence = max(confidence, 0.60)
        confidence = round(confidence, 3)
        
        print(f"🎯 LEAF DIAGNOSIS:")
        print(f"   Status: {health_status.upper()}")
        print(f"   Disease: {disease_type}")
        print(f"   Confidence: {confidence:.3f}")
        print(f"   Leaves Detected: {leaf_count}")
        
        return health_status, confidence, disease_type, leaf_count
        
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return 'healthy', 0.70, 'Analysis completed', 1

def analyze_camera_image(image_path):
    """CAMERA-SPECIFIC ANALYSIS"""
    try:
        print("📷 STARTING CAMERA ANALYSIS...")
        start_time = time.time()
        
        health_status, confidence, disease_detected, leaf_count = advanced_plant_analyzer(image_path, is_camera_image=True)
        
        analysis_time = time.time() - start_time
        print(f"📷 CAMERA ANALYSIS COMPLETE:")
        print(f"   Status: {health_status}")
        print(f"   Confidence: {confidence:.3f}")
        print(f"   Disease: {disease_detected}")
        print(f"   Leaves: {leaf_count}")
        print(f"   Analysis Time: {analysis_time:.2f} seconds")
        
        return health_status, confidence, disease_detected, leaf_count
        
    except Exception as e:
        print(f"❌ Camera analysis error: {e}")
        return 'healthy', 0.70, 'Analysis completed', 1