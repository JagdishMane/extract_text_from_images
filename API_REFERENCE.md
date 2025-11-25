# API Reference & Complete Documentation

## Table of Contents
1. [TextExtractionPipeline](#textextractionpipeline)
2. [TextExtractor](#textextractor)
3. [TextTranslator](#texttranslator)
4. [TextReplacer](#textreplacer)
5. [AdvancedImageProcessor](#advancedimageprocessor)
6. [Utilities](#utilities)
7. [Configuration](#configuration)

---

## TextExtractionPipeline

Main orchestration class that coordinates all components.

### Initialization

```python
from src.pipeline import TextExtractionPipeline

pipeline = TextExtractionPipeline(
    tesseract_cmd: str = None,
    google_credentials_path: str = None
)
```

**Parameters:**
- `tesseract_cmd` (str, optional): Path to Tesseract executable. Required on Windows if not in PATH.
- `google_credentials_path` (str, optional): Path to Google Cloud credentials JSON file.

### Methods

#### process_image()

Process a single image through the complete pipeline.

```python
result = pipeline.process_image(
    image_path: str,
    output_path: str = None,
    save_intermediate: bool = False
) -> Dict
```

**Parameters:**
- `image_path` (str): Path to input image file
- `output_path` (str, optional): Path to save output image
- `save_intermediate` (bool): Save intermediate results (detected text regions)

**Returns:** Dictionary with keys:
- `success` (bool): Whether processing was successful
- `input_path` (str): Input image path
- `output_path` (str): Output image path
- `image` (np.ndarray): Processed image
- `text_regions` (List): Detected text regions
- `extracted_text` (str): Combined extracted text
- `translations` (List): List of translation results
  - `original` (str): Original text
  - `translated` (str): Translated text
  - `position` (Dict): Text location {x, y, width, height}

**Example:**
```python
result = pipeline.process_image("data/input/image.png", "data/output/result.png")
if result['success']:
    for trans in result['translations']:
        print(f"{trans['original']} → {trans['translated']}")
```

#### process_batch()

Process multiple images in a folder.

```python
results = pipeline.process_batch(
    input_folder: str,
    output_folder: str,
    file_extensions: List[str] = None
) -> List[Dict]
```

**Parameters:**
- `input_folder` (str): Folder containing input images
- `output_folder` (str): Folder to save output images
- `file_extensions` (List[str], optional): File extensions to process. Default: ['.jpg', '.png', '.jpeg', '.bmp']

**Returns:** List of result dictionaries (one per image)

**Example:**
```python
results = pipeline.process_batch("data/input", "data/output")
print(f"Processed {len(results)} images")
```

#### visualize_comparison()

Create side-by-side comparison image.

```python
comparison = pipeline.visualize_comparison(
    original_image: np.ndarray,
    processed_image: np.ndarray,
    output_path: str = None
) -> np.ndarray
```

**Parameters:**
- `original_image` (np.ndarray): Original image
- `processed_image` (np.ndarray): Processed image
- `output_path` (str, optional): Path to save comparison

**Returns:** Comparison image (side-by-side)

---

## TextExtractor

Handles text extraction and OCR operations.

### Initialization

```python
from src.text_extractor import TextExtractor

extractor = TextExtractor(tesseract_cmd: str = None)
```

### Methods

#### extract_text_with_regions()

Extract text and bounding boxes from image.

```python
result = extractor.extract_text_with_regions(image_path: str) -> Dict
```

**Returns:** Dictionary with:
- `image` (np.ndarray): Original image
- `gray` (np.ndarray): Grayscale version
- `height` (int): Image height
- `width` (int): Image width
- `text_regions` (List[Dict]): Detected text regions with:
  - `text` (str): Extracted text
  - `x`, `y` (int): Position
  - `width`, `height` (int): Region dimensions
  - `confidence` (float): Detection confidence

#### draw_text_regions()

Visualize detected text regions with bounding boxes.

```python
image_with_boxes = extractor.draw_text_regions(
    image: np.ndarray,
    text_regions: List[Dict]
) -> np.ndarray
```

#### get_combined_text()

Combine all extracted text into single string.

```python
text = extractor.get_combined_text(text_regions: List[Dict]) -> str
```

---

## TextTranslator

Handles text translation to English.

### Initialization

```python
from src.translator import TextTranslator

translator = TextTranslator(google_credentials_path: str = None)
```

### Methods

#### translate_text_regions()

Translate text in each region.

```python
translated = translator.translate_text_regions(
    text_regions: List[Dict]
) -> List[Dict]
```

**Returns:** Updated regions with additional keys:
- `original_text` (str): Original text
- `translated_text` (str): Translated text

#### translate_combined_text()

Translate combined text string.

```python
translated = translator.translate_combined_text(text: str) -> str
```

---

## TextReplacer

Handles text removal and replacement in images.

### Initialization

```python
from src.text_replacer import TextReplacer

replacer = TextReplacer(method: str = 'telea')
```

**Parameters:**
- `method` (str): 'telea' (fast) or 'ns' (Navier-Stokes, better quality)

### Methods

#### replace_text_regions()

Replace text regions with translated text.

```python
result = replacer.replace_text_regions(
    image: np.ndarray,
    text_regions: List[Dict],
    translated_texts: List[str] = None
) -> np.ndarray
```

#### create_text_mask()

Create mask of all text regions.

```python
mask = replacer.create_text_mask(
    image_shape: Tuple,
    text_regions: List[Dict],
    dilation: int = 2
) -> np.ndarray
```

#### smart_inpaint()

Perform smart inpainting with multiple methods.

```python
inpainted = replacer.smart_inpaint(
    image: np.ndarray,
    mask: np.ndarray
) -> np.ndarray
```

---

## AdvancedImageProcessor

Advanced image processing techniques.

### Methods

#### enhance_image_for_ocr()

Enhance image for better OCR results.

```python
enhanced = AdvancedImageProcessor.enhance_image_for_ocr(
    image: np.ndarray
) -> np.ndarray
```

Uses CLAHE and bilateral filtering.

#### detect_text_regions_advanced()

Detect text regions using contours.

```python
regions = AdvancedImageProcessor.detect_text_regions_advanced(
    image: np.ndarray,
    min_area: int = 50
) -> List[Tuple]
```

Returns list of (x, y, w, h) tuples.

#### apply_super_resolution()

Upscale image for better text clarity.

```python
upscaled = AdvancedImageProcessor.apply_super_resolution(
    image: np.ndarray,
    scale: int = 2
) -> np.ndarray
```

#### remove_background()

Remove light background to enhance text.

```python
result = AdvancedImageProcessor.remove_background(
    image: np.ndarray,
    threshold: int = 200
) -> np.ndarray
```

#### deskew_image()

Correct image rotation/skew.

```python
deskewed = AdvancedImageProcessor.deskew_image(
    image: np.ndarray
) -> np.ndarray
```

#### denoise_image()

Denoise image using various methods.

```python
denoised = AdvancedImageProcessor.denoise_image(
    image: np.ndarray,
    method: str = 'bilateral'  # 'bilateral', 'nlm', 'morphological'
) -> np.ndarray
```

---

## TextAnalyzer

Analyze extracted text and regions.

### Methods

#### get_text_statistics()

Get statistics about text regions.

```python
stats = TextAnalyzer.get_text_statistics(
    text_regions: List[Dict]
) -> Dict
```

Returns:
- `total_regions` (int): Number of regions
- `avg_confidence` (float): Average confidence
- `min_confidence`, `max_confidence` (float)
- `avg_area`, `min_area`, `max_area` (int): Region areas in pixels

#### calculate_text_density()

Calculate percentage of image covered by text.

```python
density = TextAnalyzer.calculate_text_density(
    image: np.ndarray,
    text_regions: List
) -> float
```

Returns percentage (0-100).

---

## Utilities

### ImageUtils

Image manipulation utilities.

```python
from src.utils import ImageUtils

# Resize while maintaining aspect ratio
resized = ImageUtils.resize_image(image, max_width=2000, max_height=2000)

# Crop region
cropped = ImageUtils.crop_image(image, x=10, y=20, width=100, height=100)

# Rotate image
rotated = ImageUtils.rotate_image(image, angle=45)

# Pad image
padded = ImageUtils.pad_image(image, target_size=(500, 500))

# Convert color space
rgb = ImageUtils.convert_color_space(image, 'RGB')
```

### FileUtils

File operation utilities.

```python
from src.utils import FileUtils

# Get all images in folder
files = FileUtils.get_image_files("./input")

# Create output filename
output = FileUtils.create_output_filename("input.png", "_processed")

# Ensure directory exists
FileUtils.ensure_directory("output_folder")

# Get file size
size = FileUtils.get_file_size("image.png")
```

### ValidationUtils

Input validation utilities.

```python
from src.utils import ValidationUtils

# Validate image file
is_valid = ValidationUtils.validate_image_path("image.png")

# Validate region dictionary
is_valid = ValidationUtils.validate_region_dict(region_dict)

# Validate translation result
is_valid = ValidationUtils.validate_translation_result(trans_dict)
```

### PerformanceUtils

Performance and comparison utilities.

```python
from src.utils import PerformanceUtils

# Get image statistics
stats = PerformanceUtils.get_image_stats(image)

# Compare two images
comparison = PerformanceUtils.compare_images(img1, img2)
# Returns: mse, psnr, correlation, identical
```

### TextUtils

Text processing utilities.

```python
from src.utils import TextUtils

# Clean text
clean = TextUtils.clean_text("  Hello,  World!  ")

# Truncate text
short = TextUtils.truncate_text("Long text here", max_length=10)

# Count words
count = TextUtils.count_words("Hello world")

# Extract numbers
numbers = TextUtils.extract_numbers("Price: $123.45")
```

---

## Configuration

### Config Classes

```python
from src.config import Config, DevelopmentConfig, ProductionConfig, TestConfig

# Get config for environment
config = Config.ensure_directories()
```

### Configuration Options

#### OCR Settings
```python
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
MIN_CONFIDENCE = 30  # 0-100
MIN_TEXT_AREA = 20  # pixels
```

#### Translation Settings
```python
GOOGLE_CREDENTIALS_PATH = None
USE_FALLBACK_TRANSLATION = True
TRANSLATION_TIMEOUT = 10  # seconds
```

#### Image Processing
```python
INPAINTING_METHOD = 'telea'  # 'telea' or 'ns'
INPAINTING_RADIUS = 3
TEXT_REGION_PADDING = 5
DENOISE_METHOD = 'bilateral'
```

#### Text Replacement
```python
FONT_COLOR = (255, 255, 255)  # White
FONT_THICKNESS = 1
ADD_SHADOW = True
```

#### Output
```python
OUTPUT_FORMAT = '.png'
SAVE_INTERMEDIATE = False
SAVE_COMPARISON = False
```

---

## Constants

### Text Region Dictionary Structure

```python
{
    'text': str,           # Extracted text
    'x': int,             # Left coordinate
    'y': int,             # Top coordinate
    'width': int,         # Region width
    'height': int,        # Region height
    'confidence': float,  # Detection confidence (0-100)
    'original_text': str, # Original before translation
    'translated_text': str  # Translated text
}
```

### Result Dictionary Structure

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
            'position': {
                'x': int,
                'y': int,
                'width': int,
                'height': int
            }
        }
    ]
}
```

---

## Error Handling

All classes include comprehensive error handling:

```python
try:
    result = pipeline.process_image("image.png", "output.png")
except FileNotFoundError as e:
    print(f"Image not found: {e}")
except Exception as e:
    print(f"Processing error: {e}")
```

Common exceptions:
- `FileNotFoundError`: Image file not found
- `ValueError`: Invalid input parameters
- `RuntimeError`: Processing error
- `ConnectionError`: API connection issues

---

## Performance Tips

1. **Resize large images** before processing:
   ```python
   from src.utils import ImageUtils
   image = ImageUtils.resize_image(image, 2000, 2000)
   ```

2. **Use faster inpainting** for speed:
   ```python
   replacer = TextReplacer(method='telea')
   ```

3. **Batch process** multiple images:
   ```python
   pipeline.process_batch("input/", "output/")
   ```

4. **Configure settings** in `src/config.py`:
   ```python
   MIN_CONFIDENCE = 40  # Stricter filtering
   DENOISE_METHOD = 'bilateral'  # Faster
   ```

---

## Examples

### Complete Example

```python
from src.pipeline import TextExtractionPipeline
from src.advanced_processor import AdvancedImageProcessor
import cv2

# Initialize
pipeline = TextExtractionPipeline()

# Load and enhance image
image = cv2.imread("document.jpg")
enhanced = AdvancedImageProcessor.enhance_image_for_ocr(image)

# Process
result = pipeline.process_image("document.jpg", "translated.jpg")

# Display results
if result['success']:
    print(f"Translations found: {len(result['translations'])}")
    for trans in result['translations']:
        print(f"  {trans['original']} → {trans['translated']}")
else:
    print(f"Error: {result.get('message')}")
```

### Batch Processing with Monitoring

```python
results = pipeline.process_batch("documents/", "translated_documents/")

successful = 0
failed = 0

for result in results:
    if result['success']:
        successful += 1
        print(f"✓ {result['input_path']}")
    else:
        failed += 1
        print(f"✗ {result['file']}: {result['error']}")

print(f"Batch complete: {successful} succeeded, {failed} failed")
```

---

## Changelog

### Version 1.0.0
- Initial release
- Core OCR functionality
- Translation support
- Text replacement with inpainting
- Batch processing
- Comprehensive documentation

---

For more information, see:
- README.md - Complete overview
- INSTALLATION.md - Setup instructions
- QUICK_START.md - 5-minute quick start
- PROJECT_SUMMARY.md - Project details
