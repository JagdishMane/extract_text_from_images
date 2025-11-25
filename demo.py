"""
Demo Script
Shows how to use the text extraction and translation pipeline
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pipeline import TextExtractionPipeline
from pathlib import Path


def demo_single_image():
    """Demo: Process a single image"""
    print("=" * 60)
    print("DEMO: Processing Single Image")
    print("=" * 60)
    
    # Initialize pipeline
    # If you have Google Cloud credentials, set the path here
    pipeline = TextExtractionPipeline()
    
    # Process image
    input_path = "data/input/sample.png"
    output_path = "data/output/result.png"
    
    # Check if sample image exists
    if not os.path.exists(input_path):
        print(f"\nPlease place an image at: {os.path.abspath(input_path)}")
        print("Supported formats: .jpg, .png, .jpeg, .bmp")
        return
    
    print(f"\nProcessing: {input_path}")
    result = pipeline.process_image(input_path, output_path, save_intermediate=True)
    
    if result['success']:
        print(f"\n✓ Processing successful!")
        print(f"Output saved to: {output_path}")
        
        print(f"\nExtracted and Translated Text:")
        print("-" * 40)
        for i, trans in enumerate(result['translations'], 1):
            print(f"{i}. Original: {trans['original']}")
            print(f"   Translated: {trans['translated']}")
            print(f"   Position: x={trans['position']['x']}, y={trans['position']['y']}")
    else:
        print(f"\n✗ Processing failed: {result.get('message', 'Unknown error')}")


def demo_batch_processing():
    """Demo: Process multiple images in a folder"""
    print("\n" + "=" * 60)
    print("DEMO: Batch Processing")
    print("=" * 60)
    
    input_folder = "data/input"
    output_folder = "data/output/batch"
    
    if not os.path.exists(input_folder):
        print(f"Please create folder: {os.path.abspath(input_folder)}")
        return
    
    # Count images in folder
    image_count = len([f for f in os.listdir(input_folder)
                      if f.lower().endswith(('.jpg', '.png', '.jpeg', '.bmp'))])
    
    if image_count == 0:
        print(f"\nNo images found in {input_folder}")
        print("Supported formats: .jpg, .png, .jpeg, .bmp")
        return
    
    print(f"\nFound {image_count} images to process")
    print(f"Output folder: {output_folder}")
    
    pipeline = TextExtractionPipeline()
    results = pipeline.process_batch(input_folder, output_folder)
    
    print(f"\nBatch Processing Results:")
    print("-" * 40)
    successful = sum(1 for r in results if r.get('success', False))
    print(f"Successfully processed: {successful}/{len(results)}")
    
    for result in results:
        if result['success']:
            print(f"✓ {result['input_path']}")
        else:
            print(f"✗ {result.get('file', 'Unknown')}: {result.get('error', 'Unknown error')}")


def demo_comparison():
    """Demo: Create comparison visualization"""
    print("\n" + "=" * 60)
    print("DEMO: Create Comparison Image")
    print("=" * 60)
    
    pipeline = TextExtractionPipeline()
    input_path = "data/input/sample.png"
    output_path = "data/output/result.png"
    comparison_path = "data/output/comparison.png"
    
    if not os.path.exists(input_path) or not os.path.exists(output_path):
        print("\nPlease run single image demo first")
        return
    
    import cv2
    original = cv2.imread(input_path)
    processed = cv2.imread(output_path)
    
    if original is not None and processed is not None:
        pipeline.visualize_comparison(original, processed, comparison_path)
        print(f"\nComparison image saved to: {comparison_path}")
    else:
        print("Could not load images for comparison")


def main():
    """Run all demos"""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║     Text Extraction & Translation Pipeline Demo            ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    # Ensure output folder exists
    os.makedirs("data/output", exist_ok=True)
    
    # Run demos
    demo_single_image()
    demo_batch_processing()
    
    print("\n" + "=" * 60)
    print("Demo completed!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Add images to 'data/input/' folder")
    print("2. Run this script again to process images")
    print("3. Check 'data/output/' for results")
    print("\nFor API translation:")
    print("- Set Google Cloud credentials path in the code")
    print("- Or use fallback MyMemory Translation API (slower but free)")


if __name__ == "__main__":
    main()
