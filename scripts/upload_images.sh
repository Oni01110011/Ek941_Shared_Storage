#!/bin/bash
# Upload test images to MinIO

set -e

MINIO_ENDPOINT="${MINIO_ENDPOINT:-localhost:9000}"
MINIO_ACCESS_KEY="${MINIO_ACCESS_KEY:-minioadmin}"
MINIO_SECRET_KEY="${MINIO_SECRET_KEY:-minioadmin123}"
BUCKET="raw-images"

# Check for mc (MinIO Client)
if ! command -v mc &> /dev/null; then
    echo "MinIO Client (mc) not found. Installing..."
    brew install minio/stable/mc 2>/dev/null || {
        echo "Please install mc manually: https://min.io/docs/minio/linux/reference/minio-mc.html"
        exit 1
    }
fi

# Configure mc alias
mc alias set myminio "http://${MINIO_ENDPOINT}" "${MINIO_ACCESS_KEY}" "${MINIO_SECRET_KEY}" 2>/dev/null

# Check if test-images directory exists
if [ ! -d "test-images" ]; then
    echo "test-images directory not found. Run generate_test_images.sh first."
    exit 1
fi

# Upload images
echo "Uploading images to MinIO..."
mc cp test-images/*.jpg myminio/${BUCKET}/

echo -e "\nUploaded files:"
mc ls myminio/${BUCKET}/

echo -e "\nDone!"
