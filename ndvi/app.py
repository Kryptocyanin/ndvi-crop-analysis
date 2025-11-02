from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import numpy as np
from PIL import Image
import cv2
import tensorflow as tf
from datetime import datetime
import json

app = Flask(__name__, static_folder='static')
CORS(app)

UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'
MODEL_FOLDER = 'models'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)
os.makedirs(MODEL_FOLDER, exist_ok=True)

# Global variables to track session data
session_data = {
    'images': [],
    'health_counts': {'healthy': 0, 'unhealthy': 0}
}

def calculate_ndvi(image_array):
    """
    Calculate NDVI from RGB image using Red and NIR approximation
    Correct Formula: NDVI = (NIR - Red) / (NIR + Red)
    
    For RGB images without true NIR:
    - Use ExGR (Excess Green - Red) method for better vegetation detection
    - Formula: NIR_approx = Green * 2 - Red
    This provides better separation between vegetation and non-vegetation
    """
    # Convert to float for calculations
    image_float = image_array.astype(np.float32)
    
    # Extract Red and Green channels
    red = image_float[:, :, 0]
    green = image_float[:, :, 1]
    
    # Better NIR approximation using ExGR method
    # NIR ≈ 2 * Green - Red (provides better vegetation separation)
    nir = 2.0 * green - red
    
    # Ensure NIR values are positive (clip to valid range)
    nir = np.clip(nir, 1, 255)  # Minimum 1 to avoid division issues
    
    # Calculate correct NDVI formula: (NIR - Red) / (NIR + Red)
    numerator = nir - red
    denominator = nir + red
    
    # Avoid division by zero
    denominator = np.where(denominator == 0, 1e-10, denominator)
    
    # Calculate NDVI
    ndvi = numerator / denominator
    
    # Clip NDVI to valid range [-1, 1]
    ndvi = np.clip(ndvi, -1, 1)
    
    # Normalize NDVI to 0-255 for visualization
    ndvi_normalized = ((ndvi + 1) / 2) * 255
    
    return ndvi, ndvi_normalized

def preprocess_ndvi_for_cnn(ndvi_array, target_size=(64, 64)):
    """
    Preprocess NDVI array for CNN input
    """
    # Resize to target size
    ndvi_resized = cv2.resize(ndvi_array, target_size)
    
    # Normalize to [0, 1]
    ndvi_normalized = ndvi_resized / 255.0
    
    # Add channel dimension if needed
    if len(ndvi_normalized.shape) == 2:
        ndvi_normalized = ndvi_normalized.reshape(target_size[0], target_size[1], 1)
    
    # Add batch dimension
    ndvi_normalized = np.expand_dims(ndvi_normalized, axis=0)
    
    return ndvi_normalized

def build_cnn_model():
    """
    Build and compile CNN model for NDVI-based crop health classification
    """
    model = tf.keras.Sequential([
        tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(64, 64, 1)),
        tf.keras.layers.MaxPooling2D((2, 2)),
        tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D((2, 2)),
        tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D((2, 2)),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.Dropout(0.5),
        tf.keras.layers.Dense(1, activation='sigmoid')
    ])
    
    model.compile(optimizer='adam',
                  loss='binary_crossentropy',
                  metrics=['accuracy'])
    
    return model

# Initialize model
cnn_model = None
model_path = os.path.join(MODEL_FOLDER, 'crop_health_model.h5')

def get_or_create_model():
    """Get existing model or create new one"""
    global cnn_model
    
    if cnn_model is None:
        if os.path.exists(model_path):
            cnn_model = tf.keras.models.load_model(model_path)
        else:
            cnn_model = build_cnn_model()
            # Train with synthetic data to initialize weights
            train_synthetic_model(cnn_model)
            cnn_model.save(model_path)
    
    return cnn_model

def train_synthetic_model(model):
    """Train model with synthetic NDVI data"""
    # Generate synthetic training data with more realistic patterns
    X_train = []
    y_train = []
    
    # Generate 500 samples for better training
    for _ in range(500):
        # Generate healthy NDVI (higher values, typically > 0.3)
        # Add spatial patterns to simulate real vegetation
        healthy_base = np.random.uniform(0.4, 0.8)
        healthy_ndvi = np.random.normal(healthy_base, 0.1, (64, 64, 1))
        healthy_ndvi = np.clip(healthy_ndvi, 0.3, 0.9)
        X_train.append(healthy_ndvi)
        y_train.append(1)  # Healthy
        
        # Generate unhealthy NDVI (lower values, typically < 0.3)
        unhealthy_base = np.random.uniform(-0.1, 0.25)
        unhealthy_ndvi = np.random.normal(unhealthy_base, 0.1, (64, 64, 1))
        unhealthy_ndvi = np.clip(unhealthy_ndvi, -0.2, 0.3)
        X_train.append(unhealthy_ndvi)
        y_train.append(0)  # Unhealthy
    
    X_train = np.array(X_train)
    y_train = np.array(y_train)
    
    # Train model with more epochs for better accuracy
    model.fit(X_train, y_train, epochs=20, batch_size=32, verbose=0, shuffle=True)

@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory('static', 'index.html')

@app.route('/upload', methods=['POST'])
def upload_image():
    """Handle image upload and process NDVI"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        filename = f"{timestamp}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Load and process image
        image = Image.open(filepath)
        image_array = np.array(image)
        
        # Ensure RGB format
        if len(image_array.shape) == 2:
            image_array = cv2.cvtColor(image_array, cv2.COLOR_GRAY2RGB)
        elif image_array.shape[2] == 4:
            image_array = cv2.cvtColor(image_array, cv2.COLOR_RGBA2RGB)
        
        # Calculate NDVI
        ndvi, ndvi_normalized = calculate_ndvi(image_array)
        
        # Calculate average NDVI value
        avg_ndvi = float(np.mean(ndvi))
        
        # PRIMARY CLASSIFICATION: Use NDVI threshold (scientifically proven)
        # NDVI > 0.3 = Healthy vegetation, NDVI <= 0.3 = Unhealthy/stressed
        if avg_ndvi > 0.3:
            primary_classification = 'healthy'
            ndvi_confidence = min(100, ((avg_ndvi - 0.3) / 0.5) * 100)
        else:
            primary_classification = 'unhealthy'
            ndvi_confidence = min(100, ((0.3 - avg_ndvi) / 0.3) * 100)
        
        # SECONDARY VERIFICATION: Use CNN for pattern recognition
        # Preprocess for CNN
        ndvi_cnn_input = preprocess_ndvi_for_cnn(ndvi_normalized)
        
        # Get model and predict
        model = get_or_create_model()
        cnn_prediction = model.predict(ndvi_cnn_input, verbose=0)
        cnn_probability = float(cnn_prediction[0][0])
        
        # Combine NDVI and CNN for final decision
        # Weight: 70% NDVI (primary), 30% CNN (verification)
        combined_score = (ndvi_confidence * 0.7) + (cnn_probability * 100 * 0.3)
        
        # Final health status (NDVI takes precedence)
        health_status = primary_classification
        confidence = combined_score
        
        # Save NDVI visualization
        ndvi_uint8 = ndvi_normalized.astype(np.uint8)
        ndvi_colored = cv2.applyColorMap(ndvi_uint8, cv2.COLORMAP_JET)
        ndvi_filename = f"ndvi_{filename}"
        ndvi_filepath = os.path.join(RESULTS_FOLDER, ndvi_filename)
        cv2.imwrite(ndvi_filepath, ndvi_colored)
        
        # Update session data
        session_data['images'].append({
            'filename': filename,
            'ndvi_filename': ndvi_filename,
            'avg_ndvi': avg_ndvi,
            'health_status': health_status,
            'confidence': confidence,
            'timestamp': timestamp
        })
        session_data['health_counts'][health_status] += 1
        
        return jsonify({
            'success': True,
            'image_id': len(session_data['images']) - 1,
            'avg_ndvi': avg_ndvi,
            'health_status': health_status,
            'confidence': round(confidence, 2),
            'ndvi_filename': ndvi_filename
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/session/stats', methods=['GET'])
def get_session_stats():
    """Get statistics about the current session"""
    if not session_data['images']:
        return jsonify({'message': 'No images processed yet'})
    
    total_images = len(session_data['images'])
    healthy_count = session_data['health_counts']['healthy']
    unhealthy_count = session_data['health_counts']['unhealthy']
    
    avg_ndvi_values = [img['avg_ndvi'] for img in session_data['images']]
    overall_avg_ndvi = np.mean(avg_ndvi_values)
    
    health_percentage = {
        'healthy': round((healthy_count / total_images) * 100, 2),
        'unhealthy': round((unhealthy_count / total_images) * 100, 2)
    }
    
    return jsonify({
        'total_images': total_images,
        'healthy_count': healthy_count,
        'unhealthy_count': unhealthy_count,
        'health_percentage': health_percentage,
        'overall_avg_ndvi': round(overall_avg_ndvi, 4),
        'images': session_data['images']
    })

@app.route('/session/reset', methods=['POST'])
def reset_session():
    """Reset the session data"""
    global session_data
    session_data = {
        'images': [],
        'health_counts': {'healthy': 0, 'unhealthy': 0}
    }
    return jsonify({'success': True, 'message': 'Session reset successfully'})

@app.route('/results/<filename>')
def get_result_image(filename):
    """Serve result images"""
    return send_from_directory(RESULTS_FOLDER, filename)

@app.route('/uploads/<filename>')
def get_uploaded_image(filename):
    """Serve uploaded images"""
    return send_from_directory(UPLOAD_FOLDER, filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

