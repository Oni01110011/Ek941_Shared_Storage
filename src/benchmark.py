#!/usr/bin/env python3
"""
MinIO Benchmark Tool
Performance testing for distributed object storage.
"""

import os
import io
import time
import random
import string
import argparse
import json
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List
from concurrent.futures import ThreadPoolExecutor, as_completed

from minio import Minio

@dataclass
class BenchmarkResult:
    """Result of a single benchmark operation."""
    operation: str
    object_size_bytes: int
    duration_ms: float
    throughput_mbps: float
    success: bool
    error: str = ""

@dataclass 
class BenchmarkSummary:
    """Summary of benchmark run."""
    test_name: str
    timestamp: str
    endpoint: str
    total_operations: int
    successful_operations: int
    failed_operations: int
    total_bytes: int
    total_time_seconds: float
    avg_latency_ms: float
    min_latency_ms: float
    max_latency_ms: float
    throughput_mbps: float
    operations_per_second: float

class MinIOBenchmark:
    """Benchmark tool for MinIO performance testing."""
    
    def __init__(
        self,
        endpoint: str = "localhost:9000",
        access_key: str = "minioadmin",
        secret_key: str = "minioadmin123",
        secure: bool = False,
        bucket: str = "benchmark"
    ):
        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
        self.bucket = bucket
        self.endpoint = endpoint
        self._ensure_bucket()
    
    def _ensure_bucket(self):
        """Ensure benchmark bucket exists."""
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)
    
    def _generate_data(self, size_bytes: int) -> bytes:
        """Generate random data of specified size."""
        return os.urandom(size_bytes)
    
    def _generate_object_name(self, prefix: str = "bench") -> str:
        """Generate unique object name."""
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        return f"{prefix}_{suffix}"
    
    def benchmark_put(self, size_bytes: int, object_name: str = None) -> BenchmarkResult:
        """Benchmark PUT operation."""
        if object_name is None:
            object_name = self._generate_object_name("put")
        
        data = self._generate_data(size_bytes)
        
        try:
            start = time.perf_counter()
            self.client.put_object(
                self.bucket,
                object_name,
                io.BytesIO(data),
                length=size_bytes
            )
            duration = (time.perf_counter() - start) * 1000  # ms
            throughput = (size_bytes / 1024 / 1024) / (duration / 1000)  # MB/s
            
            return BenchmarkResult(
                operation="PUT",
                object_size_bytes=size_bytes,
                duration_ms=duration,
                throughput_mbps=throughput,
                success=True
            )
        except Exception as e:
            return BenchmarkResult(
                operation="PUT",
                object_size_bytes=size_bytes,
                duration_ms=0,
                throughput_mbps=0,
                success=False,
                error=str(e)
            )
    
    def benchmark_get(self, object_name: str, expected_size: int) -> BenchmarkResult:
        """Benchmark GET operation."""
        try:
            start = time.perf_counter()
            response = self.client.get_object(self.bucket, object_name)
            data = response.read()
            response.close()
            response.release_conn()
            duration = (time.perf_counter() - start) * 1000  # ms
            throughput = (len(data) / 1024 / 1024) / (duration / 1000)  # MB/s
            
            return BenchmarkResult(
                operation="GET",
                object_size_bytes=len(data),
                duration_ms=duration,
                throughput_mbps=throughput,
                success=True
            )
        except Exception as e:
            return BenchmarkResult(
                operation="GET",
                object_size_bytes=expected_size,
                duration_ms=0,
                throughput_mbps=0,
                success=False,
                error=str(e)
            )
    
    def benchmark_delete(self, object_name: str) -> BenchmarkResult:
        """Benchmark DELETE operation."""
        try:
            start = time.perf_counter()
            self.client.remove_object(self.bucket, object_name)
            duration = (time.perf_counter() - start) * 1000  # ms
            
            return BenchmarkResult(
                operation="DELETE",
                object_size_bytes=0,
                duration_ms=duration,
                throughput_mbps=0,
                success=True
            )
        except Exception as e:
            return BenchmarkResult(
                operation="DELETE",
                object_size_bytes=0,
                duration_ms=0,
                throughput_mbps=0,
                success=False,
                error=str(e)
            )
    
    def run_sequential_benchmark(
        self,
        num_objects: int = 100,
        object_size_kb: int = 1024,
        include_delete: bool = True
    ) -> dict:
        """Run sequential PUT/GET/DELETE benchmark."""
        print(f"\n{'='*60}")
        print(f"SEQUENTIAL BENCHMARK")
        print(f"Objects: {num_objects}, Size: {object_size_kb}KB each")
        print(f"{'='*60}")
        
        size_bytes = object_size_kb * 1024
        put_results: List[BenchmarkResult] = []
        get_results: List[BenchmarkResult] = []
        delete_results: List[BenchmarkResult] = []
        objects = []
        
        # PUT phase
        print("\n[PUT Phase]")
        start_put = time.perf_counter()
        for i in range(num_objects):
            object_name = f"seq_bench_{i}"
            result = self.benchmark_put(size_bytes, object_name)
            put_results.append(result)
            objects.append(object_name)
            if (i + 1) % 10 == 0:
                print(f"  PUT progress: {i+1}/{num_objects}")
        put_time = time.perf_counter() - start_put
        
        # GET phase
        print("\n[GET Phase]")
        start_get = time.perf_counter()
        for i, obj in enumerate(objects):
            result = self.benchmark_get(obj, size_bytes)
            get_results.append(result)
            if (i + 1) % 10 == 0:
                print(f"  GET progress: {i+1}/{num_objects}")
        get_time = time.perf_counter() - start_get
        
        # DELETE phase
        if include_delete:
            print("\n[DELETE Phase]")
            start_delete = time.perf_counter()
            for i, obj in enumerate(objects):
                result = self.benchmark_delete(obj)
                delete_results.append(result)
                if (i + 1) % 10 == 0:
                    print(f"  DELETE progress: {i+1}/{num_objects}")
            delete_time = time.perf_counter() - start_delete
        
        # Calculate summaries
        return {
            "put": self._calculate_summary("Sequential PUT", put_results, put_time),
            "get": self._calculate_summary("Sequential GET", get_results, get_time),
            "delete": self._calculate_summary("Sequential DELETE", delete_results, delete_time) if include_delete else None
        }
    
    def run_parallel_benchmark(
        self,
        num_objects: int = 100,
        object_size_kb: int = 1024,
        max_workers: int = 10,
        include_delete: bool = True
    ) -> dict:
        """Run parallel PUT/GET/DELETE benchmark."""
        print(f"\n{'='*60}")
        print(f"PARALLEL BENCHMARK")
        print(f"Objects: {num_objects}, Size: {object_size_kb}KB, Workers: {max_workers}")
        print(f"{'='*60}")
        
        size_bytes = object_size_kb * 1024
        objects = [f"par_bench_{i}" for i in range(num_objects)]
        
        # Parallel PUT
        print("\n[Parallel PUT Phase]")
        put_results = []
        start_put = time.perf_counter()
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.benchmark_put, size_bytes, obj): obj 
                for obj in objects
            }
            for future in as_completed(futures):
                put_results.append(future.result())
        put_time = time.perf_counter() - start_put
        print(f"  Completed {len(put_results)} PUT operations in {put_time:.2f}s")
        
        # Parallel GET
        print("\n[Parallel GET Phase]")
        get_results = []
        start_get = time.perf_counter()
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.benchmark_get, obj, size_bytes): obj 
                for obj in objects
            }
            for future in as_completed(futures):
                get_results.append(future.result())
        get_time = time.perf_counter() - start_get
        print(f"  Completed {len(get_results)} GET operations in {get_time:.2f}s")
        
        # Parallel DELETE
        delete_results = []
        delete_time = 0
        if include_delete:
            print("\n[Parallel DELETE Phase]")
            start_delete = time.perf_counter()
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = {
                    executor.submit(self.benchmark_delete, obj): obj 
                    for obj in objects
                }
                for future in as_completed(futures):
                    delete_results.append(future.result())
            delete_time = time.perf_counter() - start_delete
            print(f"  Completed {len(delete_results)} DELETE operations in {delete_time:.2f}s")
        
        return {
            "put": self._calculate_summary("Parallel PUT", put_results, put_time),
            "get": self._calculate_summary("Parallel GET", get_results, get_time),
            "delete": self._calculate_summary("Parallel DELETE", delete_results, delete_time) if include_delete else None
        }
    
    def _calculate_summary(
        self, 
        test_name: str, 
        results: List[BenchmarkResult],
        total_time: float
    ) -> BenchmarkSummary:
        """Calculate summary statistics from results."""
        successful = [r for r in results if r.success]
        failed = [r for r in results if not r.success]
        
        latencies = [r.duration_ms for r in successful] if successful else [0]
        total_bytes = sum(r.object_size_bytes for r in successful)
        
        return BenchmarkSummary(
            test_name=test_name,
            timestamp=datetime.now().isoformat(),
            endpoint=self.endpoint,
            total_operations=len(results),
            successful_operations=len(successful),
            failed_operations=len(failed),
            total_bytes=total_bytes,
            total_time_seconds=total_time,
            avg_latency_ms=sum(latencies) / len(latencies),
            min_latency_ms=min(latencies),
            max_latency_ms=max(latencies),
            throughput_mbps=(total_bytes / 1024 / 1024) / total_time if total_time > 0 else 0,
            operations_per_second=len(successful) / total_time if total_time > 0 else 0
        )
    
    def cleanup(self):
        """Remove all benchmark objects."""
        print("\nCleaning up benchmark bucket...")
        objects = self.client.list_objects(self.bucket, prefix="", recursive=True)
        for obj in objects:
            self.client.remove_object(self.bucket, obj.object_name)
        print("Cleanup complete.")


def print_summary(summary: BenchmarkSummary):
    """Pretty print benchmark summary."""
    print(f"\n--- {summary.test_name} ---")
    print(f"Endpoint: {summary.endpoint}")
    print(f"Operations: {summary.successful_operations}/{summary.total_operations} successful")
    print(f"Total Data: {summary.total_bytes / 1024 / 1024:.2f} MB")
    print(f"Total Time: {summary.total_time_seconds:.2f} s")
    print(f"Throughput: {summary.throughput_mbps:.2f} MB/s")
    print(f"IOPS: {summary.operations_per_second:.2f} ops/s")
    print(f"Latency (avg/min/max): {summary.avg_latency_ms:.2f}/{summary.min_latency_ms:.2f}/{summary.max_latency_ms:.2f} ms")


def main():
    parser = argparse.ArgumentParser(description="MinIO Benchmark Tool")
    parser.add_argument("--endpoint", default=os.getenv("MINIO_ENDPOINT", "localhost:9000"))
    parser.add_argument("--access-key", default=os.getenv("MINIO_ACCESS_KEY", "minioadmin"))
    parser.add_argument("--secret-key", default=os.getenv("MINIO_SECRET_KEY", "minioadmin123"))
    parser.add_argument("--objects", type=int, default=50, help="Number of objects")
    parser.add_argument("--size", type=int, default=1024, help="Object size in KB")
    parser.add_argument("--workers", type=int, default=10, help="Parallel workers")
    parser.add_argument("--sequential", action="store_true", help="Run sequential benchmark")
    parser.add_argument("--parallel", action="store_true", help="Run parallel benchmark")
    parser.add_argument("--output", type=str, help="Output JSON file")
    
    args = parser.parse_args()
    
    # Default to both if neither specified
    if not args.sequential and not args.parallel:
        args.sequential = True
        args.parallel = True
    
    benchmark = MinIOBenchmark(
        endpoint=args.endpoint,
        access_key=args.access_key,
        secret_key=args.secret_key
    )
    
    all_results = {}
    
    if args.sequential:
        results = benchmark.run_sequential_benchmark(
            num_objects=args.objects,
            object_size_kb=args.size
        )
        all_results["sequential"] = results
        for key, summary in results.items():
            if summary:
                print_summary(summary)
    
    if args.parallel:
        results = benchmark.run_parallel_benchmark(
            num_objects=args.objects,
            object_size_kb=args.size,
            max_workers=args.workers
        )
        all_results["parallel"] = results
        for key, summary in results.items():
            if summary:
                print_summary(summary)
    
    # Output JSON if requested
    if args.output:
        output_data = {}
        for test_type, results in all_results.items():
            output_data[test_type] = {
                k: asdict(v) if v else None 
                for k, v in results.items()
            }
        with open(args.output, 'w') as f:
            json.dump(output_data, f, indent=2)
        print(f"\nResults saved to {args.output}")


if __name__ == "__main__":
    main()
