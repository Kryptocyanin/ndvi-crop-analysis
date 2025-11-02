# Drone-Based NDVI for Crop Health Monitoring

A web application that analyzes crop images using NDVI (Normalized Difference Vegetation Index) technology combined with CNN (Convolutional Neural Network) to predict crop health status.

## Features

- 🌾 **NDVI Calculation**: Automatically calculates NDVI values from uploaded crop images
- 🤖 **CNN Classification**: Uses deep learning to classify crops as healthy or unhealthy
- 📊 **Real-time Visualization**: Displays NDVI heatmaps and trend analysis
- 📈 **Session Statistics**: Tracks healthy vs unhealthy crops across multiple uploads
- 🎨 **Modern UI**: Beautiful, responsive interface with drag-and-drop support
- 🔄 **Multi-image Support**: Process multiple images in a single session

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ndvi
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the Flask server**
   ```bash
   python app.py
   ```

2. **Open your browser**
   Navigate to `http://localhost:5000`

3. **Upload crop images**
   - Drag and drop images onto the upload area, or
   - Click "Choose Images" to browse your files

4. **View results**
   - See individual image NDVI values and health predictions
   - Monitor session statistics
   - Analyze trends with interactive charts and heatmaps

## How It Works

### NDVI Calculation
- Converts RGB images to NDVI values using Red and approximated Near-Infrared channels
- NDVI values range from -1 to +1:
  - **Healthy crops**: NDVI > 0.3 (indicates healthy vegetation)
  - **Unhealthy crops**: NDVI ≤ 0.3 (indicates stressed/diseased vegetation)

### CNN Classification
- Pre-trained CNN model analyzes NDVI patterns
- Model architecture:
  - 3 convolutional layers with max pooling
  - Fully connected layers with dropout
  - Binary classification (healthy/unhealthy)

### Session Tracking
- Maintains statistics across multiple uploads
- Generates heatmaps showing crop health distribution
- Provides trend analysis over time

## Project Structure

```
ndvi/
├── app.py                 # Flask backend application
├── static/
│   ├── index.html        # Frontend interface
│   ├── styles.css        # Styling
│   └── app.js            # Client-side logic
├── uploads/              # Uploaded images (auto-created)
├── results/              # Processed NDVI images (auto-created)
├── models/               # Saved CNN models (auto-created)
└── requirements.txt      # Python dependencies
```

## Technologies Used

- **Backend**: Flask (Python web framework)
- **ML/DL**: TensorFlow, Keras
- **Image Processing**: OpenCV, PIL, NumPy
- **Frontend**: HTML5, CSS3, JavaScript
- **Visualization**: Chart.js, Canvas API

## License

MIT License

## Acknowledgments

- NDVI technology for vegetation analysis
- Deep learning for agricultural applications

