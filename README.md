# Text Extraction, Translation & Replacement Pipeline

A comprehensive Python project for extracting text from images, translating it to English, and creating new images with replaced text while preserving the original image structure.

## Features

- **Text Extraction**: Uses Tesseract OCR with OpenCV preprocessing for accurate text detection
- **Text Translation**: Supports both Google Cloud Translation API and fallback MyMemory API
- **Smart Text Replacement**: Uses OpenCV inpainting (Telea and Navier-Stokes methods) to remove text and preserve image content
- **Batch Processing**: Process multiple images at once
- **Visualization**: Generate comparison images of original vs processed results
- **Flexible Configuration**: Support for custom Tesseract paths and Google credentials

## Project Structure

```
extract_text_from_images/
├── src/
│   ├── text_extractor.py      # OCR and text detection
│   ├── translator.py           # Text translation module
│   ├── text_replacer.py        # Text removal and replacement
│   └── pipeline.py             # Main orchestration pipeline
├── data/
│   ├── input/                  # Place input images here
│   └── output/                 # Processed images saved here
├── models/                     # Placeholder for ML models
├── demo.py                     # Demo script
├── requirements.txt            # Project dependencies
└── README.md                   # This file
```

## Installation

### Prerequisites
- Python 3.8+
- Tesseract OCR (required for text extraction)
- Git

### Step 1: Install Tesseract

#### Windows
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location (C:\Program Files\Tesseract-OCR)
3. Or set custom path in code

#### Linux
```bash
sudo apt-get install tesseract-ocr
```

#### macOS
```bash
brew install tesseract
```

### Step 2: Clone and Setup Project

```bash
git clone https://github.com/JagdishMane/extract_text_from_images.git
cd extract_text_from_images
```

### Step 3: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Quick Start

```python
from src.pipeline import TextExtractionPipeline

# Initialize pipeline
pipeline = TextExtractionPipeline()

# Process image
result = pipeline.process_image(
    image_path="data/input/image.png",
    output_path="data/output/result.png",
    save_intermediate=True
)

# Access results
print(f"Success: {result['success']}")
print(f"Translations: {result['translations']}")
```

### Using the Demo Script

```bash
python demo.py
```

The demo will:
1. Process a single image
2. Perform batch processing on all images in `data/input/`
3. Create comparison visualizations

### Advanced Usage

#### With Google Cloud Translation API

1. Set up Google Cloud credentials:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"
   ```

2. Use in code:
   ```python
   pipeline = TextExtractionPipeline(
       google_credentials_path="/path/to/credentials.json"
   )
   ```

#### Batch Processing

```python
results = pipeline.process_batch(
    input_folder="data/input",
    output_folder="data/output/batch"
)

for result in results:
    if result['success']:
        print(f"Processed: {result['input_path']}")
```

#### Custom Tesseract Path

```python
# Windows example
pipeline = TextExtractionPipeline(
    tesseract_cmd=r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
```

## How It Works

### 1. Text Extraction
- Converts image to grayscale
- Applies preprocessing (thresholding, morphological operations, denoising)
- Uses Tesseract OCR to detect text and extract bounding boxes
- Returns text regions with confidence scores

### 2. Translation
- Detects the language of extracted text
- Translates to English using:
  - Google Cloud Translation API (if configured)
  - MyMemory Translation API (free fallback)
- Handles translation errors gracefully

### 3. Text Replacement
- Creates a mask for detected text regions
- Uses OpenCV inpainting algorithms:
  - **Telea Algorithm**: Fast, good for thin text
  - **Navier-Stokes Algorithm**: Slower, better quality
- Blends inpainted regions with original image
- Adds translated text at original locations with automatic centering
- Applies shadow effects for better readability

## Technologies Used

### Core Libraries
- **OpenCV (cv2)**: Image processing, inpainting, text rendering
- **Tesseract OCR**: Text detection and recognition
- **Pillow**: Image manipulation
- **NumPy/SciPy**: Array operations and image processing

### APIs
- **Google Cloud Translation**: Professional translation service
- **MyMemory Translation**: Free translation fallback

### Algorithms
- **Inpainting (Telea)**: Fast algorithm for texture synthesis
- **Inpainting (Navier-Stokes)**: Physics-based approach for image reconstruction
- **Alpha Blending**: Smooth region blending
- **Morphological Operations**: Image preprocessing and mask dilation

## Output Structure

Each processed image produces:
- `result.png`: Final image with replaced text
- `result_detected.png`: Image showing detected text regions (when save_intermediate=True)

Results dictionary includes:
```python
{
    'success': bool,
    'input_path': str,
    'output_path': str,
    'image': np.ndarray,
    'text_regions': List[Dict],
    'extracted_text': str,
    'translations': [
        {
            'original': str,
            'translated': str,
            'position': {'x': int, 'y': int, 'width': int, 'height': int}
        }
    ]
}
```

## Supported Image Formats

- PNG (.png)
- JPEG (.jpg, .jpeg)
- BMP (.bmp)
- TIFF (.tiff, .tif)

## Performance Considerations

- **Image Size**: Works best with images 300x300 to 4000x4000 pixels
- **Text Size**: Optimal for text with font size 10px or larger
- **Languages**: Supports all languages supported by Tesseract and Google Translate
- **Processing Time**: 
  - Single image: 2-10 seconds (depending on size and complexity)
  - Batch: ~2-10 seconds per image

## Troubleshooting

### Tesseract Not Found
```python
# Set explicit path
pytesseract.pytesseract.pytesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### No Text Detected
- Ensure image has clear, readable text
- Try adjusting preprocessing parameters in `text_extractor.py`
- Increase image contrast before processing

### Poor Translation Quality
- Use Google Cloud API for better results (currently using free MyMemory API)
- Ensure text is in a single language
- Manually correct translations if needed

### Inpainting Not Working Well
- Try changing inpainting method: `TextReplacer(method='ns')`
- Ensure text region masks are accurate
- Use higher quality source images

## Future Enhancements

- [ ] Deep learning-based text detection (YOLO, Faster R-CNN)
- [ ] GAN-based inpainting for more natural results
- [ ] Support for handwritten text
- [ ] Multi-language detection and specialized handling
- [ ] Web interface for easy usage
- [ ] Real-time video processing
- [ ] Format preservation (fonts, styles, colors)

## License

This project is part of USD AAI-521 Applied Computer Vision course.

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues or questions:
- Check existing issues on GitHub
- Review the troubleshooting section
- Create a new issue with detailed information

## Author

Jagdish Mane
