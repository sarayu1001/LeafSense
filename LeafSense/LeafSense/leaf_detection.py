import cv2
import numpy as np
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings('ignore')

def enhanced_leaf_detection(img_array):
    """ADVANCED LEAF DETECTION WITH MULTIPLE VALIDATION LAYERS"""
    try:
        height, width = img_array.shape[0], img_array.shape[1]
        total_pixels = height * width
        
        print(f"🔍 ADVANCED LEAF DETECTION ANALYSIS:")
        print(f"   Image Dimensions: {width}x{height}")
        print(f"   Total Pixels: {total_pixels:,}")
        
        # ===== 1. QUICK HUMAN FACE DETECTION =====
        # Only check for faces if image is large enough
        if height > 100 and width > 100:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))
            
            if len(faces) > 0:
                print(f"🚫 HUMAN FACE DETECTED - {len(faces)} face(s) found")
                return False
        
        # Convert to multiple color spaces for comprehensive analysis
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
        
        # ===== 2. ENHANCED COLOR ANALYSIS =====
        # Primary green detection (healthy leaves)
        green_mask1 = cv2.inRange(hsv, np.array([35, 40, 40]), np.array([85, 255, 255]))
        green_ratio1 = np.sum(green_mask1 > 0) / total_pixels
        
        # Extended green range (diseased/yellowing leaves)
        green_mask2 = cv2.inRange(hsv, np.array([25, 30, 30]), np.array([95, 255, 255]))
        green_ratio2 = np.sum(green_mask2 > 0) / total_pixels
        
        # Brown/Yellow detection (autumn leaves, diseases)
        brown_yellow_mask = cv2.inRange(hsv, np.array([10, 30, 30]), np.array([30, 255, 200]))
        brown_yellow_ratio = np.sum(brown_yellow_mask > 0) / total_pixels
        
        # Additional plant color ranges
        dark_green_mask = cv2.inRange(hsv, np.array([25, 40, 20]), np.array([35, 255, 150]))
        dark_green_ratio = np.sum(dark_green_mask > 0) / total_pixels
        
        total_plant_ratio = green_ratio2 + brown_yellow_ratio + dark_green_ratio
        
        # ===== 3. SKIN DETECTION (less strict) =====
        # Only reject if very high skin ratio AND low plant ratio
        skin_mask1 = cv2.inRange(hsv, np.array([0, 20, 70]), np.array([20, 150, 255]))
        skin_mask2 = cv2.inRange(hsv, np.array([160, 20, 70]), np.array([180, 150, 255]))
        skin_mask = cv2.bitwise_or(skin_mask1, skin_mask2)
        skin_ratio = np.sum(skin_mask > 0) / total_pixels
        
        # Only reject if it's clearly a human image (high skin, low plants)
        if skin_ratio > 0.4 and total_plant_ratio < 0.1:
            print(f"🚫 HIGH SKIN COLOR RATIO DETECTED: {skin_ratio:.3f}")
            return False
        
        # ===== 4. TEXTURE ANALYSIS =====
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        texture_variance = np.var(gray)
        
        # If image is extremely uniform (likely artificial/not leaf)
        if texture_variance < 30 and total_plant_ratio < 0.1:
            print(f"🚫 IMAGE TOO UNIFORM (artificial object): {texture_variance:.0f}")
            return False
        
        # ===== 5. ADVANCED TEXTURE ANALYSIS =====
        texture_entropy = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Enhanced edge detection for leaf veins
        edges = cv2.Canny(gray, 30, 100)
        edge_density = np.sum(edges > 0) / total_pixels
        
        # ===== 6. SHAPE AND CONTOUR ANALYSIS =====
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contour_areas = [cv2.contourArea(cnt) for cnt in contours if cv2.contourArea(cnt) > 50]
        total_contour_area = sum(contour_areas)
        contour_coverage = total_contour_area / total_pixels if total_pixels > 0 else 0
        
        # ===== 7. ENHANCED COLOR CLUSTERING =====
        pixels = img_array.reshape(-1, 3)
        sample_size = min(2000, pixels.shape[0])
        sample_pixels = pixels[np.random.choice(pixels.shape[0], sample_size, replace=False)]
        
        # Dynamic clustering based on image complexity
        n_clusters = min(8, max(3, sample_size // 100))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(sample_pixels)
        
        # Analyze cluster characteristics
        cluster_centers = kmeans.cluster_centers_
        plant_clusters = 0
        green_intensity_total = 0
        
        for center in cluster_centers:
            r, g, b = center
            # Enhanced plant color detection - more flexible
            is_green = (g > r * 1.1 and g > b * 1.1)  # Less strict green detection
            is_brown_yellow = (r > 80 and g > 60 and b < 120 and abs(r - g) < 60)  # More flexible brown/yellow
            is_dark_green = (g > 40 and r < 100 and b < 100 and g > r and g > b)  # Dark green detection
            
            if is_green or is_brown_yellow or is_dark_green:
                plant_clusters += 1
                if is_green:
                    green_intensity_total += g
        
        avg_green_intensity = green_intensity_total / max(plant_clusters, 1)
        
        # ===== 8. MULTI-FACTOR DECISION MAKING =====
        print(f"   Color Analysis:")
        print(f"     - Primary Green Ratio: {green_ratio1:.3f}")
        print(f"     - Extended Plant Ratio: {green_ratio2:.3f}")
        print(f"     - Brown/Yellow Ratio: {brown_yellow_ratio:.3f}")
        print(f"     - Dark Green Ratio: {dark_green_ratio:.3f}")
        print(f"     - Total Plant Coverage: {total_plant_ratio:.3f}")
        print(f"     - Skin Color Ratio: {skin_ratio:.3f}")
        
        print(f"   Texture Analysis:")
        print(f"     - Texture Variance: {texture_variance:.0f}")
        print(f"     - Texture Entropy: {texture_entropy:.2f}")
        print(f"     - Edge Density: {edge_density:.3f}")
        print(f"     - Contour Coverage: {contour_coverage:.3f}")
        
        print(f"   Clustering Analysis:")
        print(f"     - Plant Clusters: {plant_clusters}/{n_clusters}")
        print(f"     - Avg Green Intensity: {avg_green_intensity:.1f}")
        
        # ===== 9. INTELLIGENT LEAF DETECTION CRITERIA =====
        leaf_confidence = 0
        
        # Strong positive indicators
        if total_plant_ratio > 0.3:
            leaf_confidence += 0.6
        elif total_plant_ratio > 0.15:
            leaf_confidence += 0.4
        elif total_plant_ratio > 0.05:
            leaf_confidence += 0.2
        
        if plant_clusters >= 2:
            leaf_confidence += 0.3
        
        if texture_variance > 200 and edge_density > 0.02:
            leaf_confidence += 0.2
        
        if contour_coverage > 0.05:
            leaf_confidence += 0.2
        
        # Negative indicators (likely not a leaf)
        if total_plant_ratio < 0.02:
            leaf_confidence -= 0.6
        elif total_plant_ratio < 0.05:
            leaf_confidence -= 0.3
        
        if texture_variance < 50 and total_plant_ratio < 0.1:  # Only penalize if also low plant ratio
            leaf_confidence -= 0.2
        
        # Final decision - more lenient threshold
        is_leaf = leaf_confidence >= 0.1  
        
        print(f"🎯 LEAF DETECTION RESULT:")
        print(f"   Confidence Score: {leaf_confidence:.3f}")
        print(f"   Decision: {'LEAF' if is_leaf else 'NOT A LEAF'}")
        print(f"   Reason: {'Meets multiple leaf characteristics' if is_leaf else 'Insufficient leaf characteristics detected'}")
        
        return is_leaf
        
    except Exception as e:
        print(f"❌ Enhanced leaf detection error: {e}")
        # In case of error, be more lenient and assume it's a leaf
        try:
            hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
            green_mask = cv2.inRange(hsv, np.array([25, 30, 30]), np.array([95, 255, 255]))
            green_ratio = np.sum(green_mask > 0) / (img_array.shape[0] * img_array.shape[1])
            return green_ratio > 0.05  # More lenient fallback
        except:
            return True  # Default to True to avoid blocking valid analysis

def detect_multiple_leaves(img_array):
    """DETECT AND COUNT MULTIPLE LEAVES IN IMAGE"""
    try:
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Enhanced preprocessing for better leaf detection
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        
        # Morphological operations to close gaps
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        closed_edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(closed_edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by size and shape
        leaf_contours = []
        min_area = (img_array.shape[0] * img_array.shape[1]) * 0.005  # 0.5% of image area
        max_area = (img_array.shape[0] * img_array.shape[1]) * 0.8   # 80% of image area
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if min_area < area < max_area:
                # Basic shape check (leaves are typically elongated)
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter * perimeter)
                    if circularity < 0.8:  # Leaves are less circular
                        leaf_contours.append(contour)
        
        leaf_count = len(leaf_contours)
        print(f"🌿 MULTI-LEAF DETECTION: Found {leaf_count} potential leaves")
        
        return max(1, leaf_count)  # Always at least 1
        
    except Exception as e:
        print(f"❌ Multi-leaf detection error: {e}")
        return 1  # Default to single leaf