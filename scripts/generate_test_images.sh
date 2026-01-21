#!/bin/bash
# Generate test images for the image processing workflow

set -e

# Create test images directory
mkdir -p test-images

# Check if ImageMagick is available
if ! command -v convert &> /dev/null; then
    echo "ImageMagick not found. Installing via brew..."
    brew install imagemagick 2>/dev/null || {
        echo "Using Python to generate test images instead..."
        python3 << 'PYTHON'
from PIL import Image
import random
import os

os.makedirs('test-images', exist_ok=True)

for i in range(10):
    # Random dimensions
    width = random.randint(1920, 3840)
    height = random.randint(1080, 2160)
    
    # Random color
    color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
    
    # Create image
    img = Image.new('RGB', (width, height), color)
    
    # Add some variation
    for _ in range(100):
        x = random.randint(0, width-1)
        y = random.randint(0, height-1)
        c = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        for dx in range(-50, 50):
            for dy in range(-50, 50):
                if 0 <= x+dx < width and 0 <= y+dy < height:
                    img.putpixel((x+dx, y+dy), c)
    
    filename = f'test-images/test_image_{i:02d}.jpg'
    img.save(filename, 'JPEG', quality=95)
    print(f"Created {filename} ({width}x{height})")

print("\nDone! Created 10 test images.")
PYTHON
        exit 0
    }
fi

# Generate test images with ImageMagick
echo "Generating test images..."

for i in $(seq 1 10); do
    width=$((1920 + RANDOM % 1920))
    height=$((1080 + RANDOM % 1080))
    filename="test-images/test_image_$(printf '%02d' $i).jpg"
    
    convert -size ${width}x${height} \
        plasma:random \
        -blur 0x2 \
        -quality 95 \
        "$filename"
    
    echo "Created $filename (${width}x${height})"
done

echo -e "\nDone! Created 10 test images in test-images/"
