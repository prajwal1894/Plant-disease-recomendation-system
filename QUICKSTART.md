# 🚀 Quick Start Guide

Get the Plant Disease Classifier running in 5 minutes!

## ⚡ Super Quick Start (Windows)

1. **Open PowerShell/Command Prompt** in the `plantmain` folder

2. **Run the startup script**:
   ```bash
   .\run.bat
   ```

3. **Open your browser** to:
   ```
   http://127.0.0.1:8000
   ```

4. **Upload a plant image** and get instant diagnosis! 🌿

5. **Stop the server** by pressing `Ctrl+C`

---

## 📋 Prerequisites Check

Make sure you have:
- Python 3.8+ installed ([Download](https://www.python.org/downloads/))
- Your trained `model.h5` file
- `classes.json` file

**Check your setup**:
```bash
python test_setup.py
```

---

## 🔧 Manual Start (Alternative)

If `run.bat` doesn't work:

```bash
# Create virtual environment
python -m venv env

# Activate it
env\Scripts\activate

# Install packages
pip install -r requirements.txt

# Run the server
python app.py
```

---

## 🌐 Access Points

| Feature | URL |
|---------|-----|
| **Web App** | http://127.0.0.1:8000 |
| **API Docs** | http://127.0.0.1:8000/docs |
| **Health Check** | http://127.0.0.1:8000/api/health |

---

## 💡 Common Issues

### Q: "Model not found"
**A:** Make sure `model.h5` is in the root folder. Run:
```bash
python train.py
```

### Q: "Port 8000 already in use"
**A:** Kill the process or use a different port:
```bash
python app.py --port 8001
```

### Q: "ModuleNotFoundError: No module named 'tensorflow'"
**A:** Install dependencies:
```bash
pip install -r requirements.txt
```

### Q: Need to access from another computer?
**A:** Your IP:
```bash
ipconfig
```
Then use: `http://192.168.x.x:8000` (replace with your IP)

---

## 📱 What Happens Next?

1. **Upload Image**: Click or drag-drop a plant photo
2. **Processing**: AI analyzes the image (2-5 seconds)
3. **Results**: Get disease prediction with confidence score
4. **Details**: See all detected conditions ranked by likelihood

---

## 🎓 Next Steps

- **Improve accuracy**: Retrain with more data: `python train.py`
- **Production deploy**: Use Docker: `docker-compose up`
- **Custom branding**: Edit `static/index.html`
- **API integration**: Use `/api/predict` endpoint

---

## 📧 Support

Visit `/docs` endpoint for full API documentation.

Check `README.md` for detailed information.

---

**Version**: 1.0.0 | **Status**: ✅ Production Ready
