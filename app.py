import os
import cv2
import numpy as np
import tensorflow as tf
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io
from pathlib import Path
import json
import logging
import time
from datetime import datetime

# =========================
# LOGGING CONFIGURATION
# =========================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# =========================
# CONFIGURATION
# =========================
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(ROOT_DIR, "model.h5")
CLASSES_PATH = os.path.join(ROOT_DIR, "classes.json")
IMG_SIZE = (200, 200)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# =========================
# INITIALIZE APP
# =========================
app = FastAPI(
    title="Plant Disease Classification API",
    description="Upload plant images to detect diseases",
    version="1.0.0"
)

# Add CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# LOAD MODEL AND CLASSES
# =========================
try:
    logger.info(f"[LOADING] Model from: {MODEL_PATH}")
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")
    
    model = tf.keras.models.load_model(MODEL_PATH)
    logger.info("✅ Model loaded successfully")
except FileNotFoundError as e:
    logger.error(f"❌ Model file not found: {e}")
    model = None
except Exception as e:
    logger.error(f"❌ Error loading model: {e}")
    model = None

# Load class names
try:
    if not os.path.exists(CLASSES_PATH):
        raise FileNotFoundError(f"Classes file not found at: {CLASSES_PATH}")
    
    with open(CLASSES_PATH, 'r') as f:
        classes = json.load(f)
    logger.info(f"✅ Classes loaded: {len(classes)} classes found")
except FileNotFoundError as e:
    logger.error(f"❌ Classes file not found: {e}")
    classes = {}
except Exception as e:
    logger.error(f"❌ Error loading classes: {e}")
    classes = {}

# Mount static files
static_dir = os.path.join(ROOT_DIR, "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
    logger.warning(f"⚠️  Static directory created at: {static_dir}")
else:
    if os.path.exists(os.path.join(static_dir, "index.html")):
        logger.info(f"✅ Static files found")
    else:
        logger.warning(f"⚠️  static/index.html not found")

try:
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
except Exception as e:
    logger.error(f"❌ Failed to mount static files: {e}")

# =========================
# UTILITY FUNCTIONS
# =========================

def preprocess_image(image_data: bytes) -> np.ndarray:
    """
    Preprocess image for model prediction
    """
    try:
        # Convert bytes to image
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        
        # Resize to model input size
        image = image.resize(IMG_SIZE, Image.Resampling.LANCZOS)
        
        # Convert to numpy array and normalize
        img_array = np.array(image) / 255.0
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Image preprocessing error: {str(e)}")


def get_prediction(img_array: np.ndarray) -> dict:
    """
    Get prediction from model
    """
    try:
        predictions = model.predict(img_array, verbose=0)
        confidence = np.max(predictions[0])
        class_idx = np.argmax(predictions[0])
        
        # Get class name
        class_name = classes.get(str(class_idx), f"Unknown (Class {class_idx})")
        
        # Get all predictions with confidence scores
        all_predictions = {}
        for idx, prob in enumerate(predictions[0]):
            if prob > 0.01:  # Only include predictions > 1%
                class_label = classes.get(str(idx), f"Unknown (Class {idx})")
                all_predictions[class_label] = float(prob)
        
        # Sort by confidence
        sorted_predictions = dict(sorted(
            all_predictions.items(), 
            key=lambda x: x[1], 
            reverse=True
        ))
        
        return {
            "predicted_class": class_name,
            "confidence": float(confidence),
            "all_predictions": sorted_predictions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# =========================
# API ENDPOINTS
# =========================

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "classes_loaded": len(classes) > 0,
        "total_classes": len(classes)
    }


@app.get("/api/classes")
async def get_classes():
    """Get list of all plant disease classes"""
    return {
        "classes": classes,
        "total": len(classes)
    }


@app.post("/api/predict")
async def predict(file: UploadFile = File(...)):
    """
    Predict plant disease from uploaded image
    
    Returns:
    - predicted_class: The disease class
    - confidence: Confidence score (0-1)
    - all_predictions: All predictions with scores
    """
    
    start_time = time.time()
    
    if model is None:
        logger.error("Model not loaded for prediction request")
        raise HTTPException(status_code=500, detail="Model not loaded. Please contact support.")
    
    if not classes:
        logger.error("Classes not loaded for prediction request")
        raise HTTPException(status_code=500, detail="Classes not loaded. Please contact support.")
    
    # Validate file type
    allowed_extensions = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'}
    file_ext = file.filename.split('.')[-1].lower()
    
    if file_ext not in allowed_extensions:
        logger.warning(f"Invalid file extension attempted: {file_ext} from file: {file.filename}")
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Read image data
        image_data = await file.read()
        
        # Check file size
        if len(image_data) > MAX_FILE_SIZE:
            logger.warning(f"File size exceeded: {len(image_data) / 1024 / 1024:.1f}MB")
            raise HTTPException(
                status_code=400, 
                detail=f"File size exceeds maximum of {MAX_FILE_SIZE / 1024 / 1024}MB"
            )
        
        # Preprocess image
        processed_image = preprocess_image(image_data)
        
        # Get prediction
        result = get_prediction(processed_image)
        
        elapsed_time = time.time() - start_time
        logger.info(f"✅ Prediction successful for {file.filename} in {elapsed_time:.2f}s - Class: {result['predicted_class']}, Confidence: {result['confidence']:.2%}")
        
        return {
            "success": True,
            "filename": file.filename,
            "result": result,
            "processing_time_ms": round(elapsed_time * 1000, 2)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during prediction: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/")
async def serve_frontend():
    """Serve the main HTML file"""
    html_path = os.path.join(ROOT_DIR, "static", "index.html")
    if os.path.exists(html_path):
        return FileResponse(html_path, media_type="text/html")
    else:
        return JSONResponse(
            status_code=500,
            content={"error": "Frontend not found"}
        )


# =========================
# RUN APPLICATION
# =========================
if __name__ == "__main__":
    import uvicorn
    
    logger.info("="*70)
    logger.info("🌱 PLANT DISEASE CLASSIFICATION - FASTAPI SERVER")
    logger.info("="*70)
    logger.info(f"📁 Root Directory: {ROOT_DIR}")
    logger.info(f"🤖 Model Status: {'✅ Loaded' if model else '❌ Not Found'}")
    logger.info(f"📊 Classes Status: {'✅ Loaded' if classes else '❌ Not Found'} - {len(classes)} classes")
    logger.info("="*70)
    logger.info("🚀 Starting server on http://127.0.0.1:8000")
    logger.info("📖 API Docs: http://127.0.0.1:8000/docs")
    logger.info("="*70 + "\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
