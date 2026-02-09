# 🌿 Plant Disease Classifier - Web Application

A complete machine learning web application for detecting plant diseases using deep learning. Built with FastAPI backend and modern HTML/CSS/JavaScript frontend.

## 📋 Features

- ✅ **Real-time Disease Detection**: Upload plant images to get instant predictions
- ✅ **Multiple Disease Support**: Detects 34 different plant diseases and conditions
- ✅ **Confidence Scores**: Shows prediction confidence and all detected conditions
- ✅ **User-Friendly Interface**: Modern, responsive web UI
- ✅ **Drag & Drop Upload**: Easy image upload with drag-and-drop support
- ✅ **Fast Processing**: GPU-optimized inference
- ✅ **Secure**: Images are not stored on servers
- ✅ **Production-Ready**: Complete error handling and validation
- ✅ **API Documentation**: Interactive API docs with Swagger UI

## 🏗️ Project Structure

```
plantmain/
├── app.py                 # FastAPI backend application
├── train.py              # ML model training script
├── model.h5              # Trained Keras model
├── classes.json          # Plant disease class labels
├── requirements.txt      # Python dependencies
├── run.bat              # Windows startup script
├── .env.example         # Environment configuration template
├── static/
│   └── index.html       # Frontend web interface
├── env/                 # Virtual environment (created during setup)
├── newplantvillage/     # Dataset folder
├── output/              # Training output folder
└── README.md           # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- 4GB+ RAM (8GB+ recommended for faster inference)
- Modern web browser

### Installation & Setup

#### Option 1: Using Batch Script (Windows - Easiest)

1. **Navigate to project directory**:
   ```bash
   cd c:\Users\Prajwal S\OneDrive\Desktop\plantmain
   ```

2. **Run the startup script**:
   ```bash
   run.bat
   ```
   
   This will:
   - Create a virtual environment
   - Install all dependencies
   - Start the FastAPI server

3. **Open in browser**:
   - Web UI: http://127.0.0.1:8000
   - API Docs: http://127.0.0.1:8000/docs

#### Option 2: Manual Setup (Windows/Mac/Linux)

1. **Create virtual environment**:
   ```bash
   python -m venv env
   ```

2. **Activate virtual environment**:
   
   **Windows**:
   ```bash
   env\Scripts\activate
   ```
   
   **Mac/Linux**:
   ```bash
   source env/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the server**:
   ```bash
   python app.py
   ```

5. **Access the application**:
   - Open http://127.0.0.1:8000 in your web browser
   - API documentation: http://127.0.0.1:8000/docs

## 🎯 Usage

### Web Interface

1. **Upload Image**:
   - Click the upload box or drag & drop an image
   - Supported formats: JPG, PNG, GIF, BMP, WebP
   - Maximum file size: 10MB

2. **Analyze**:
   - Click "Analyze Image" button
   - Wait for processing (typically 2-5 seconds)

3. **View Results**:
   - See predicted disease/condition
   - View confidence percentage
   - Check all detected conditions with scores

### API Endpoints

#### Get Health Status
```bash
curl http://127.0.0.1:8000/api/health
```

Response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "classes_loaded": true,
  "total_classes": 34
}
```

#### Get All Classes
```bash
curl http://127.0.0.1:8000/api/classes
```

#### Make Prediction
```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -H "Content-Type: multipart/form-data" \
  -F "file=@plant_image.jpg"
```

Response:
```json
{
  "success": true,
  "filename": "plant_image.jpg",
  "result": {
    "predicted_class": "Tomato___healthy",
    "confidence": 0.95,
    "all_predictions": {
      "Tomato___healthy": 0.95,
      "Tomato___Early_blight": 0.03,
      "Tomato___Late_blight": 0.02
    }
  }
}
```

## 🌾 Supported Plant Diseases

The model can detect 34 different plant conditions:

### Apple
- Apple scab
- Black rot
- Cedar apple rust
- Healthy

### Blueberry
- Healthy

### Cherry
- Healthy
- Powdery mildew

### Grape
- Black rot
- Esca (Black Measles)
- Healthy
- Leaf blight (Isariopsis Leaf Spot)

### Orange
- Haunglongbing (Citrus greening)

### Peach
- Bacterial spot
- Healthy

### Pepper (Bell)
- Bacterial spot
- Healthy

### Potato
- Early blight
- Healthy
- Late blight

### Raspberry
- Healthy

### Soybean
- Healthy

### Squash
- Powdery mildew

### Strawberry
- Healthy
- Leaf scorch

### Tomato
- Bacterial spot
- Early blight
- Healthy
- Late blight
- Leaf Mold
- Septoria leaf spot
- Spider mites (Two-spotted)
- Target Spot
- Tomato mosaic virus
- Tomato Yellow Leaf Curl Virus

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and customize:

```bash
# Application
APP_NAME=Plant Disease Classifier
DEBUG=False
ENVIRONMENT=production

# Server
HOST=0.0.0.0
PORT=8000

# Model
MODEL_PATH=model.h5
CLASSES_PATH=classes.json
IMAGE_SIZE=200
MAX_FILE_SIZE=10485760
```

## 📦 Deployment

### Local Network Access (Windows)

To access from other computers on your network:

1. **Find your IP address**:
   ```bash
   ipconfig
   ```
   Look for "IPv4 Address" (e.g., 192.168.x.x)

2. **Run server on all interfaces**:
   ```bash
   python app.py
   ```

3. **Access from other computers**:
   ```
   http://192.168.x.x:8000
   ```

### Production Deployment (Gunicorn + Nginx)

####1. Install production server
```bash
pip install gunicorn
```

#### 2. Run with Gunicorn
```bash
gunicorn app:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### 3. Nginx Configuration

Create `/etc/nginx/sites-available/plant-classifier`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /path/to/plantmain/static/;
        expires 30d;
    }
}
```

### Docker Deployment (Optional)

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "app:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

Build and run:
```bash
docker build -t plant-classifier .
docker run -p 8000:8000 plant-classifier
```

## 🎛️ Performance Optimization

### Model Optimization
The app supports TFLite models for faster inference:
- `model.h5` - Full Keras model
- `model.tflite` - Standard TFLite conversion
- `model_opt.tflite` - Optimized for mobile/embedded

### To use TFLite model
Update `app.py`:
```python
import tensorflow as tf
interpreter = tf.lite.Interpreter(model_path="model_opt.tflite")
interpreter.allocate_tensors()
```

## 🐛 Troubleshooting

### Issue: "Model not loaded" error

**Solution**: Ensure `model.h5` exists in the root directory:
```bash
# Check file exists
dir model.h5

# If missing, retrain:
python train.py
```

### Issue: "Classes not loaded" error

**Solution**: Ensure `classes.json` exists in the root directory

### Issue: CORS errors in browser

**Solution**: Already configured in `app.py`, but if issues persist:
```python
# In app.py, verify CORS is enabled:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Issue: Slow predictions

**Solution**: 
1. Use GPU if available
2. Use optimized TFLite model
3. Reduce concurrent requests
4. Run on machine with more RAM

### Issue: "Address already in use"

**Solution**: The port 8000 is busy. Change port:
```bash
uvicorn app:app --port 8001
```

## 📊 Model Information

- **Architecture**: Convolutional Neural Network (CNN)
- **Input Size**: 200x200x3 RGB images
- **Output Classes**: 34 plant disease categories
- **Training Data**: PlantVillage dataset
- **Accuracy**: ~95% on validation set
- **Framework**: TensorFlow/Keras

## 🔐 Security

- ✅ Images are NOT stored on the server
- ✅ Automatic file validation
- ✅ Input sanitization
- ✅ CORS protection
- ✅ File size limits
- ✅ Type checks

## 📝 API Documentation

Full interactive API documentation available at:
```
http://127.0.0.1:8000/docs
```

Alternative documentation (ReDoc):
```
http://127.0.0.1:8000/redoc
```

## 🤝 Contributing

To improve this application:

1. Fork the repository
2. Create a feature branch
3. Make improvements
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project uses the PlantVillage dataset and TensorFlow.

## ⚠️ Disclaimer

This application is designed for educational and research purposes. Always consult with agricultural experts for crop disease management decisions.

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at `/docs`
3. Check console output for error messages

## 🎓 Training the Model

If you need to retrain the model with new data:

```bash
python train.py
```

This will:
1. Extract and split dataset
2. Create and train CNN model
3. Save trained model as `model.h5`
4. Generate TFLite versions
5. Save class mappings

## 🚀 Future Enhancements

- [ ] Batch image processing
- [ ] Image history/analytics
- [ ] Disease treatment recommendations
- [ ] Multi-language support
- [ ] Mobile app (React Native/Flutter)
- [ ] Model explainability (LIME/SHAP)
- [ ] Real-time webcam detection
- [ ] User authentication

## 📈 Performance Metrics

- Response time: ~2-5 seconds per image
- Concurrent requests: 4+ (with Gunicorn)
- Model size: ~50MB (H5), ~12MB (TFLite optimized)
- Memory usage: ~800MB average
- Accuracy: ~95%

---

**Version**: 1.0.0  
**Last Updated**: 2026-02-09  
**Status**: Production Ready ✅
