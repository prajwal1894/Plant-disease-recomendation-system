# Plant Disease Classifier - API Documentation

## Base URL
```
http://127.0.0.1:8000
```

## Authentication
No authentication required (open API)

## Content Type
- **Request**: `multipart/form-data` for file uploads, `application/json` for queries
- **Response**: `application/json`

---

## Endpoints

### 1. Health Check
Check if the API is running and model is loaded.

**Endpoint**: `GET /api/health`

**Description**: Returns the current health status of the API, including whether the model and classes are loaded.

**Request**:
```bash
curl http://127.0.0.1:8000/api/health
```

**Response** (200 OK):
```json
{
  "status": "healthy",
  "model_loaded": true,
  "classes_loaded": true,
  "total_classes": 34
}
```

**Response Keys**:
- `status`: String - Current API status ("healthy", "degraded", "offline")
- `model_loaded`: Boolean - Whether the ML model is loaded
- `classes_loaded`: Boolean - Whether the disease classes are loaded
- `total_classes`: Integer - Total number of disease categories

---

### 2. Get All Classes
Retrieve the complete list of plant disease classes the model can detect.

**Endpoint**: `GET /api/classes`

**Description**: Returns all 34 disease categories with their numeric IDs.

**Request**:
```bash
curl http://127.0.0.1:8000/api/classes
```

**Response** (200 OK):
```json
{
  "classes": {
    "0": "Apple___Apple_scab",
    "1": "Apple___Black_rot",
    "2": "Apple___Cedar_apple_rust",
    "3": "Apple___healthy",
    ...
    "33": "Tomato___Tomato_Yellow_Leaf_Curl_Virus"
  },
  "total": 34
}
```

**Response Keys**:
- `classes`: Object - Map of class ID to disease name
- `total`: Integer - Total number of classes

---

### 3. Predict Disease (Main Endpoint)
Upload a plant image and get disease prediction with confidence scores.

**Endpoint**: `POST /api/predict`

**Description**: Analyzes an uploaded plant image and returns the predicted disease/condition along with confidence scores for all detected classes.

**Request**:
```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -H "Content-Type: multipart/form-data" \
  -F "file=@plant_image.jpg"
```

**Request Parameters**:
- `file` (required): Image file
  - Supported formats: JPG, JPEG, PNG, GIF, BMP, WebP
  - Maximum size: 10 MB
  - Recommended: RGB image, clear view of affected area

**Response** (200 OK):
```json
{
  "success": true,
  "filename": "plant_image.jpg",
  "result": {
    "predicted_class": "Tomato___healthy",
    "confidence": 0.9542,
    "all_predictions": {
      "Tomato___healthy": 0.9542,
      "Tomato___Early_blight": 0.0289,
      "Tomato___Late_blight": 0.0089,
      "Tomato___Leaf_Mold": 0.0054,
      "Tomato___Septoria_leaf_spot": 0.0026
    }
  },
  "processing_time_ms": 2847.5
}
```

**Response Keys**:
- `success`: Boolean - Whether prediction was successful
- `filename`: String - Original filename
- `result`: Object - Prediction results
  - `predicted_class`: String - Most likely disease/condition
  - `confidence`: Float - Confidence score (0-1)
  - `all_predictions`: Object - All predictions with confidence scores
- `processing_time_ms`: Float - Time taken for processing

**Error Responses**:

**400 Bad Request** - Invalid file:
```json
{
  "detail": "Invalid file type. Allowed: jpg, jpeg, png, gif, bmp, webp"
}
```

**400 Bad Request** - File too large:
```json
{
  "detail": "File size exceeds maximum of 10.0MB"
}
```

**500 Internal Server Error** - Server error:
```json
{
  "detail": "Model not loaded"
}
```

---

## Root Endpoint

**Endpoint**: `GET /`

**Description**: Serves the web UI (index.html)

**Request**:
```bash
curl http://127.0.0.1:8000/
```

**Response**: HTML content (web interface)

---

## Static Files

**Endpoint**: `GET /static/...`

**Description**: Serves static files (CSS, JavaScript, images)

**Example**:
```bash
curl http://127.0.0.1:8000/static/index.html
```

---

## Interactive Documentation

**Swagger UI**: `http://127.0.0.1:8000/docs`
- Interactive API explorer
- Live endpoint testing
- Request/response examples

**ReDoc**: `http://127.0.0.1:8000/redoc`
- Alternative API documentation
- Better for reading

---

## Usage Examples

### Python Example
```python
import requests

# Predict disease
with open('plant_image.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post(
        'http://127.0.0.1:8000/api/predict',
        files=files
    )

result = response.json()
print(f"Disease: {result['result']['predicted_class']}")
print(f"Confidence: {result['result']['confidence']:.2%}")
```

### JavaScript/Fetch Example
```javascript
// Upload image and get prediction
async function predictDisease(imageFile) {
  const formData = new FormData();
  formData.append('file', imageFile);
  
  const response = await fetch('http://127.0.0.1:8000/api/predict', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  return result;
}

// Usage
const fileInput = document.getElementById('fileInput');
const predictions = await predictDisease(fileInput.files[0]);
console.log(predictions.result.predicted_class);
```

### cURL Examples

**Check Health**:
```bash
curl http://127.0.0.1:8000/api/health
```

**Get Classes**:
```bash
curl http://127.0.0.1:8000/api/classes | python -m json.tool
```

**Predict with Image**:
```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -F "file=@tomato_leaf.jpg"
```

**Pretty Print Response**:
```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -F "file=@tomato_leaf.jpg" | python -m json.tool
```

---

## Response Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful, prediction returned |
| 400 | Bad Request | Invalid file type, file too large, or malformed request |
| 422 | Unprocessable Entity | Missing required field (file) |
| 500 | Internal Server Error | Server error, model not loaded, or processing failed |
| 503 | Service Unavailable | API temporarily unavailable |

---

## Rate Limiting
Currently no rate limiting implemented. For production deployment, consider adding rate limiting:
- Requests per minute per IP
- Concurrent request limits
- Timeout limits (currently 120s for prediction)

---

## Error Handling

All errors return JSON with `detail` field:
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Data Validation

### File Upload Rules
- **Formats**: JPG, JPEG, PNG, GIF, BMP, WebP
- **Size**: Max 10 MB
- **Dimensions**: Recommended minimum 200x200 pixels
- **Color**: RGB format

### Image Processing
1. Image is resized to 200x200 pixels
2. Pixel values normalized (divided by 255)
3. Passed to CNN model for inference
4. Softmax output provides confidence scores

---

## Performance Notes

- **Average Response Time**: 2-5 seconds
- **Model Size**: ~50 MB (full H5), ~12 MB (optimized TFLite)
- **Memory Usage**: ~1 GB (with TensorFlow)
- **GPU Support**: Automatically uses GPU if available
- **Batch Processing**: Not currently supported (1 image per request)

---

## Security Considerations

- ✅ Images NOT stored after processing
- ✅ File type validation
- ✅ File size limits
- ✅ CORS enabled for web requests
- ✅ No authentication required (but can be added)
- ⚠️ For production, consider:
  - API key authentication
  - Rate limiting
  - HTTPS/TLS encryption
  - Request logging and monitoring

---

## Deployment Considerations

- Run with Gunicorn: `gunicorn app:app --workers 4`
- Use Nginx as reverse proxy
- Docker support: See Dockerfile and docker-compose.yml
- Load balancing for multiple instances
- Database for request logging (optional)

---

## Version History

- **v1.0.0** (2026-02-09): Initial release
  - 34 disease classes
  - Web UI with Swagger docs
  - FastAPI backend

---

## Support

For issues:
1. Check `/docs` endpoint for interactive testing
2. Review error messages in API response
3. Check server logs in `app.log`
4. Run `test_api.py` to diagnose issues

---

**Last Updated**: 2026-02-09 | **API Status**: ✅ Production Ready
