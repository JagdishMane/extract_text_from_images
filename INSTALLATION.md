# Installation & Setup Guide

This guide will help you set up the Text Extraction & Translation Pipeline project.

## System Requirements

- Python 3.8 or higher
- 4GB RAM minimum
- OpenCV 4.5+
- Tesseract OCR

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/JagdishMane/extract_text_from_images.git
cd extract_text_from_images
```

### 2. Install Tesseract OCR

#### Windows

1. Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer (choose default installation path: `C:\Program Files\Tesseract-OCR`)
3. Verify installation by opening PowerShell and running:
   ```powershell
   tesseract --version
   ```

#### macOS

```bash
brew install tesseract
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

#### Linux (Fedora/RHEL)

```bash
sudo yum install tesseract
```

### 3. Create Virtual Environment

#### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Install Tesseract Language Data (Optional)

For better OCR accuracy with non-English text:

```bash
# Download additional language files
# Windows - Move to: C:\Program Files\Tesseract-OCR\tessdata
# Linux/Mac - Move to: /usr/local/share/tessdata

# Example for Spanish:
# https://github.com/UB-Mannheim/tesseract/wiki -> Download spa.traineddata
```

### 6. Configure for Your System

#### Windows Users

Edit `src/config.py`:

```python
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

#### Linux/macOS Users

Leave as default:

```python
TESSERACT_CMD = None  # Uses system PATH
```

## Google Cloud Translation Setup (Optional)

For better translation quality using Google Cloud API:

### 1. Create Google Cloud Account

- Go to https://cloud.google.com/
- Create a new project

### 2. Enable Translation API

1. Go to APIs & Services
2. Search for "Cloud Translation API"
3. Click Enable

### 3. Create Service Account

1. Go to Service Accounts
2. Create new service account
3. Grant roles: Editor or Translator
4. Create JSON key
5. Download the key file

### 4. Configure in Project

```python
# In src/config.py or when initializing pipeline
pipeline = TextExtractionPipeline(
    google_credentials_path="/path/to/credentials.json"
)
```

Or set environment variable:

```bash
# Windows (PowerShell)
$env:GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"

# Linux/macOS
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"
```

## Verify Installation

Run the test suite:

```bash
python test_pipeline.py
```

You should see output like:

```
============================================================
Running Tests
============================================================

Testing TestImageUtils...
✓ Resize image test passed
✓ Crop image test passed
✓ Rotate image test passed

...

============================================================
Test Results: 10/10 passed
============================================================
```

## Run Demo

```bash
python demo.py
```

Place test images in `data/input/` folder and run the demo to see it in action.

## Troubleshooting

### Tesseract Not Found

**Error:** `pytesseract.TesseractNotFoundError`

**Solution:**

1. Verify Tesseract is installed:
   ```bash
   tesseract --version
   ```

2. Update the path in `src/config.py`:
   ```python
   import pytesseract
   pytesseract.pytesseract.pytesseract_cmd = r"C:\Path\To\tesseract.exe"
   ```

### Module Import Errors

**Error:** `ModuleNotFoundError: No module named 'cv2'`

**Solution:**

```bash
pip install --upgrade opencv-python
```

### Google Translate Connection Issues

**Error:** `RequestException` when translating

**Solution:**

1. Check internet connection
2. Enable VPN if using restricted network
3. Use fallback translation (automatic if API fails)

### Memory Issues with Large Images

**Error:** `MemoryError` when processing large images

**Solution:**

Use image resizing before processing:

```python
from src.utils import ImageUtils

image = cv2.imread("large_image.png")
image = ImageUtils.resize_image(image, max_width=2000, max_height=2000)
```

### Poor OCR Results

**Solution:**

1. Use image enhancement:
   ```python
   from src.advanced_processor import AdvancedImageProcessor
   
   enhanced = AdvancedImageProcessor.enhance_image_for_ocr(image)
   ```

2. Try different preprocessing in `src/config.py`:
   ```python
   DENOISE_METHOD = 'nlm'  # 'bilateral', 'nlm', 'morphological'
   ```

## Development Setup

For development and testing:

```bash
# Install additional development tools
pip install pytest pytest-cov black pylint

# Run tests with coverage
pytest test_pipeline.py --cov=src

# Format code
black src/

# Lint code
pylint src/
```

## Next Steps

1. Read the main [README.md](README.md) for detailed usage
2. Check [demo.py](demo.py) for example usage
3. Explore the source code in [src/](src/) directory

## Getting Help

- Check existing issues on GitHub
- Review documentation in README.md
- Examine example code in demo.py
- Check source code comments

## Platform-Specific Notes

### Windows Specific

- Use PowerShell for terminal commands
- Backslashes in paths need to be escaped: `r"C:\Path\To\Tesseract"`
- Some antivirus software may interfere with OCR

### macOS Specific

- Ensure Xcode Command Line Tools are installed: `xcode-select --install`
- Use `python3` instead of `python` if both are installed

### Linux Specific

- May need to install additional dependencies: `sudo apt-get install libsm6 libxext6`
- Desktop environment may affect display capabilities

## Performance Optimization

For faster processing:

1. **Reduce image size** - Process smaller images when possible
2. **Use GPU acceleration** - Consider CUDA support for PyTorch (future enhancement)
3. **Batch processing** - Use pipeline.process_batch() for multiple images
4. **Cache results** - Store OCR results for repeated processing
5. **Optimize inpainting** - Use 'telea' method instead of 'ns' for speed

## Updates and Maintenance

Keep the project updated:

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install --upgrade -r requirements.txt
```

Check for updates to Tesseract and other tools regularly.
