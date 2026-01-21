#!/usr/bin/env python3
"""
MinIO Image Processing Workflow
Demonstrates distributed storage with image transformation pipeline.
"""

import os
import io
import time
import logging
from datetime import datetime
from typing import Optional
from dataclasses import dataclass

from minio import Minio
from minio.error import S3Error
from PIL import Image

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class ProcessingResult:
    """Result of image processing operation."""
    original_name: str
    processed_name: str
    original_size: int
    processed_size: int
    processing_time_ms: float
    upload_time_ms: float
    download_time_ms: float
    success: bool
    error: Optional[str] = None

class MinIOImageProcessor:
    """Image processor using MinIO for distributed storage."""
    
    def __init__(
        self,
        endpoint: str = "localhost:9000",
        access_key: str = "minioadmin",
        secret_key: str = "minioadmin123",
        secure: bool = False
    ):
        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
        self.raw_bucket = "raw-images"
        self.processed_bucket = "processed-images"
        
    def ensure_buckets(self):
        """Ensure required buckets exist."""
        for bucket in [self.raw_bucket, self.processed_bucket]:
            if not self.client.bucket_exists(bucket):
                self.client.make_bucket(bucket)
                logger.info(f"Created bucket: {bucket}")
            else:
                logger.info(f"Bucket exists: {bucket}")
    
    def upload_image(self, file_path: str, object_name: Optional[str] = None) -> float:
        """Upload image to raw-images bucket. Returns upload time in ms."""
        if object_name is None:
            object_name = os.path.basename(file_path)
        
        start = time.perf_counter()
        self.client.fput_object(
            self.raw_bucket,
            object_name,
            file_path
        )
        elapsed = (time.perf_counter() - start) * 1000
        logger.info(f"Uploaded {object_name} in {elapsed:.2f}ms")
        return elapsed
    
    def download_image(self, object_name: str) -> tuple[bytes, float]:
        """Download image from raw-images bucket. Returns (data, time_ms)."""
        start = time.perf_counter()
        response = self.client.get_object(self.raw_bucket, object_name)
        data = response.read()
        response.close()
        response.release_conn()
        elapsed = (time.perf_counter() - start) * 1000
        return data, elapsed
    
    def upload_processed(self, data: bytes, object_name: str) -> float:
        """Upload processed image. Returns upload time in ms."""
        start = time.perf_counter()
        self.client.put_object(
            self.processed_bucket,
            object_name,
            io.BytesIO(data),
            length=len(data),
            content_type="image/jpeg"
        )
        elapsed = (time.perf_counter() - start) * 1000
        return elapsed
    
    def process_image(
        self,
        data: bytes,
        resize: tuple[int, int] = (800, 600),
        quality: int = 85,
        format: str = "JPEG"
    ) -> tuple[bytes, float]:
        """
        Process image: resize and convert.
        Returns (processed_data, processing_time_ms).
        """
        start = time.perf_counter()
        
        # Open image from bytes
        img = Image.open(io.BytesIO(data))
        
        # Convert to RGB if necessary (for JPEG)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        # Resize maintaining aspect ratio
        img.thumbnail(resize, Image.Resampling.LANCZOS)
        
        # Save to bytes
        output = io.BytesIO()
        img.save(output, format=format, quality=quality, optimize=True)
        processed_data = output.getvalue()
        
        elapsed = (time.perf_counter() - start) * 1000
        return processed_data, elapsed
    
    def process_single(self, object_name: str) -> ProcessingResult:
        """Process a single image from raw to processed bucket."""
        try:
            # Download
            raw_data, download_time = self.download_image(object_name)
            
            # Process
            processed_data, processing_time = self.process_image(raw_data)
            
            # Generate output name
            base_name = os.path.splitext(object_name)[0]
            processed_name = f"{base_name}_processed.jpg"
            
            # Upload
            upload_time = self.upload_processed(processed_data, processed_name)
            
            logger.info(
                f"Processed {object_name}: "
                f"download={download_time:.2f}ms, "
                f"process={processing_time:.2f}ms, "
                f"upload={upload_time:.2f}ms"
            )
            
            return ProcessingResult(
                original_name=object_name,
                processed_name=processed_name,
                original_size=len(raw_data),
                processed_size=len(processed_data),
                processing_time_ms=processing_time,
                upload_time_ms=upload_time,
                download_time_ms=download_time,
                success=True
            )
            
        except Exception as e:
            logger.error(f"Error processing {object_name}: {e}")
            return ProcessingResult(
                original_name=object_name,
                processed_name="",
                original_size=0,
                processed_size=0,
                processing_time_ms=0,
                upload_time_ms=0,
                download_time_ms=0,
                success=False,
                error=str(e)
            )
    
    def process_all(self) -> list[ProcessingResult]:
        """Process all images in raw-images bucket."""
        results = []
        objects = self.client.list_objects(self.raw_bucket)
        
        for obj in objects:
            result = self.process_single(obj.object_name)
            results.append(result)
        
        return results
    
    def get_stats(self, results: list[ProcessingResult]) -> dict:
        """Calculate statistics from processing results."""
        successful = [r for r in results if r.success]
        
        if not successful:
            return {"error": "No successful processing results"}
        
        total_download = sum(r.download_time_ms for r in successful)
        total_process = sum(r.processing_time_ms for r in successful)
        total_upload = sum(r.upload_time_ms for r in successful)
        total_original = sum(r.original_size for r in successful)
        total_processed = sum(r.processed_size for r in successful)
        
        return {
            "total_images": len(results),
            "successful": len(successful),
            "failed": len(results) - len(successful),
            "total_time_ms": total_download + total_process + total_upload,
            "avg_download_ms": total_download / len(successful),
            "avg_process_ms": total_process / len(successful),
            "avg_upload_ms": total_upload / len(successful),
            "total_original_bytes": total_original,
            "total_processed_bytes": total_processed,
            "compression_ratio": total_original / total_processed if total_processed > 0 else 0,
            "throughput_mbps": (total_original + total_processed) / 1024 / 1024 / (
                (total_download + total_process + total_upload) / 1000
            ) if (total_download + total_process + total_upload) > 0 else 0
        }


def main():
    """Main entry point."""
    # Configuration from environment
    endpoint = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    access_key = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
    secret_key = os.getenv("MINIO_SECRET_KEY", "minioadmin123")
    
    logger.info(f"Connecting to MinIO at {endpoint}")
    
    processor = MinIOImageProcessor(
        endpoint=endpoint,
        access_key=access_key,
        secret_key=secret_key
    )
    
    # Ensure buckets exist
    processor.ensure_buckets()
    
    # Process all images
    logger.info("Starting image processing workflow...")
    results = processor.process_all()
    
    # Print statistics
    stats = processor.get_stats(results)
    
    print("\n" + "="*60)
    print("IMAGE PROCESSING WORKFLOW RESULTS")
    print("="*60)
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value}")
    print("="*60)


if __name__ == "__main__":
    main()
