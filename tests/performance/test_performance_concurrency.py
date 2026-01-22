"""
Performance and concurrency testing for optics_tools system.
Tests system behavior under load, concurrent operations, and resource constraints.
"""

import pytest
import tempfile
import os
import threading
import time
from unittest.mock import Mock, patch
from pathlib import Path

from optics_tools.infrastructure.config.settings import ConfigManager
from optics_tools.infrastructure.database.connection import get_database_engine
from optics_tools.infrastructure.storage.file_storage import FileStorage


class TestConcurrencyPatterns:
    """Test concurrent operations and thread safety."""
    
    def test_concurrent_file_operations(self):
        """Test concurrent file storage operations."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = FileStorage(temp_dir)
            
            operations = []
            errors = []
            
            def worker(worker_id):
                try:
                    for i in range(5):
                        # Mix of read and write operations
                        if i % 2 == 0:
                            content = f"Worker {worker_id} Content {i}".encode()
                            filename = f"worker_{worker_id}_file_{i}.txt"
                            file_path = storage.save_file(content, filename)
                            operations.append(("write", file_path, content))
                        else:
                            # Try to read previously written files
                            if operations:
                                last_op = operations[-1]
                                if last_op[0] == "write":
                                    if storage.file_exists(os.path.basename(last_op[1])):
                                        read_content = storage.load_file(os.path.basename(last_op[1]))
                                        operations.append(("read", last_op[1], read_content))
                except Exception as e:
                    errors.append((worker_id, str(e)))
            
            # Run concurrent workers
            threads = []
            for i in range(3):
                thread = threading.Thread(target=worker, args=(i,))
                threads.append(thread)
            
            for thread in threads:
                thread.start()
            
            for thread in threads:
                thread.join()
            
            # Verify results
            assert len(errors) == 0, f"Errors in concurrent file operations: {errors}"
            
            # Verify file integrity
            for op_type, file_path, expected_content in operations:
                if op_type == "write":
                    assert storage.file_exists(os.path.basename(file_path))
                    read_back = storage.load_file(os.path.basename(file_path))
                    assert read_back == expected_content
    
    def test_database_concurrent_access(self):
        """Test concurrent database access."""
        engine = get_database_engine()
        
        results = []
        errors = []
        
        def database_worker(worker_id):
            try:
                for i in range(5):
                    from sqlmodel import Session
                    from sqlalchemy import text
                    session = Session(engine)
                    result = session.execute(text(f"SELECT {worker_id * 10 + i}")).fetchone()
                    if result:
                        results.append(result[0])
                    session.close()
                    time.sleep(0.001)  # Small delay to increase contention
            except Exception as e:
                errors.append((worker_id, str(e)))
        
        # Create multiple threads
        threads = []
        for i in range(3):
            thread = threading.Thread(target=database_worker, args=(i,))
            threads.append(thread)
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Verify results
        assert len(errors) == 0, f"Errors in concurrent database access: {errors}"
        assert len(results) == 15  # 3 workers * 5 operations each


class TestPerformanceBenchmarks:
    """Test performance characteristics and benchmarks."""
    
    def test_file_storage_performance(self):
        """Test file storage performance benchmarks."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = FileStorage(temp_dir)
            
            # Test various file sizes
            test_sizes = [1024, 10240, 102400]  # 1KB, 10KB, 100KB
            performance_results = {}
            
            for size in test_sizes:
                content = b"x" * size
                
                start_time = time.time()
                
                # Create multiple files of this size
                files = []
                for i in range(10):  # Smaller number for faster testing
                    filename = f"perf_test_{size}_{i}.bin"
                    file_path = storage.save_file(content, filename)
                    files.append(file_path)
                
                end_time = time.time()
                duration = end_time - start_time
                
                # Calculate throughput
                total_bytes = len(content) * len(files)
                throughput = total_bytes / duration / 1024  # KB/s
                
                performance_results[size] = {
                    'duration': duration,
                    'throughput': throughput,
                    'files_created': len(files)
                }
                
                # Performance assertions
                assert duration < 5.0  # Should complete within 5 seconds
                assert throughput > 10.0  # Should handle at least 10 KB/s
                assert len(files) == 10
                
                # Verify file integrity
                for file_path in files:
                    assert storage.file_exists(os.path.basename(file_path))
                    read_back = storage.load_file(os.path.basename(file_path))
                    assert len(read_back) == size
            
            # Print performance summary
            for size, results in performance_results.items():
                print(f"File size {size}B: {results['throughput']:.2f} KB/s, "
                      f"{results['files_created']} files in {results['duration']:.2f}s")
    
    def test_database_query_performance(self):
        """Test database query performance with various loads."""
        engine = get_database_engine()
        
        # Create test data by executing simple queries
        start_time = time.time()
        
        results = []
        for i in range(100):  # Smaller number for faster testing
            from sqlmodel import Session
            from sqlalchemy import text
            session = Session(engine)
            result = session.execute(text(f"SELECT {i}")).fetchone()
            if result:
                results.append(result[0])
            session.close()
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Performance assertions
        assert duration < 2.0  # Should complete 100 queries in under 2 seconds
        assert len(results) == 100
        
        throughput = len(results) / duration
        print(f"Database query throughput: {throughput:.2f} queries/second")
        assert throughput > 50  # Should handle at least 50 queries/second


class TestResourceConstraints:
    """Test system behavior under resource constraints."""
    
    def test_memory_pressure_handling(self):
        """Test system behavior under memory pressure."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = FileStorage(temp_dir)
            
            # Create memory pressure with files
            files_created = []
            try:
                for i in range(20):  # Smaller number for faster testing
                    content = b"x" * (1024 * 10)  # 10KB per file
                    filename = f"memory_pressure_{i}.bin"
                    file_path = storage.save_file(content, filename)
                    files_created.append(file_path)
            
            except MemoryError:
                pytest.skip("System memory insufficient for pressure test")
            
            # Verify all files were created successfully
            assert len(files_created) == 20
            for file_path in files_created:
                assert storage.file_exists(os.path.basename(file_path))
                read_back = storage.load_file(os.path.basename(file_path))
                assert len(read_back) == 10240  # 10KB
    
    def test_concurrent_file_limits(self):
        """Test system behavior with concurrent file operations."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = FileStorage(temp_dir)
            
            max_concurrent = 10  # Smaller for faster testing
            results = []
            errors = []
            
            def concurrent_worker(worker_id):
                try:
                    # Perform file operation
                    content = f"Concurrent worker {worker_id}".encode()
                    filename = f"concurrent_{worker_id}.txt"
                    file_path = storage.save_file(content, filename)
                    results.append(file_path)
                except Exception as e:
                    errors.append((worker_id, str(e)))
            
            # Test with concurrent execution
            threads = []
            for i in range(max_concurrent):
                thread = threading.Thread(target=concurrent_worker, args=(i,))
                threads.append(thread)
            
            start_time = time.time()
            
            for thread in threads:
                thread.start()
            
            for thread in threads:
                thread.join()
            
            end_time = time.time()
            duration = end_time - start_time
            
            # Verify results
            print(f"Concurrency {max_concurrent}: {len(results)} succeeded, "
                  f"{len(errors)} failed, {duration:.2f}s")
            
            assert len(results) == max_concurrent  # All should succeed
            assert len(errors) == 0
            
            # Verify all files exist
            for file_path in results:
                assert storage.file_exists(os.path.basename(file_path))
    
    def test_rapid_resource_operations(self):
        """Test rapid resource allocation and deallocation patterns."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = FileStorage(temp_dir)
            
            operation_results = []
            errors = []
            
            def rapid_resource_worker():
                for i in range(20):  # Smaller number for faster testing
                    try:
                        # Rapid file operations
                        content = f"Rapid operation {i}".encode()
                        filename = f"rapid_{i}.txt"
                        file_path = storage.save_file(content, filename)
                        operation_results.append(file_path)
                        
                        # Immediate read back
                        read_back = storage.load_file(os.path.basename(file_path))
                        assert read_back == content
                        
                    except Exception as e:
                        errors.append((i, str(e)))
            
            # Run with high concurrency
            threads = []
            for i in range(2):  # Smaller for faster testing
                thread = threading.Thread(target=rapid_resource_worker)
                threads.append(thread)
                thread.start()
            
            for thread in threads:
                thread.join()
            
            # Verify system handles rapid operations
            assert len(errors) == 0, f"Errors in rapid resource test: {errors}"
            assert len(operation_results) == 40  # 2 workers * 20 operations each


class TestStressTests:
    """Stress tests to identify system breaking points."""
    
    def test_sustained_load(self):
        """Test system under sustained load over time."""
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = FileStorage(temp_dir)
            
            # Run sustained operations
            duration_seconds = 3  # Shorter for faster testing
            operations_per_second = 10
            total_operations = duration_seconds * operations_per_second
            
            results = []
            errors = []
            start_time = time.time()
            
            def sustained_worker():
                while time.time() - start_time < duration_seconds:
                    try:
                        content = f"Sustained load test {time.time()}".encode()
                        filename = f"sustained_{int(time.time() * 1000)}.txt"
                        file_path = storage.save_file(content, filename)
                        results.append(file_path)
                        time.sleep(0.1)  # Small delay
                    except Exception as e:
                        errors.append(str(e))
            
            # Run sustained load with workers
            threads = []
            for i in range(2):  # Fewer workers for faster testing
                thread = threading.Thread(target=sustained_worker)
                threads.append(thread)
                thread.start()
            
            for thread in threads:
                thread.join()
            
            end_time = time.time()
            actual_duration = end_time - start_time
            
            # Verify sustained performance
            print(f"Sustained load: {len(results)} operations in {actual_duration:.2f}s, "
                  f"{len(errors)} errors")
            
            # Should handle sustained load with minimal errors
            error_rate = len(errors) / (len(results) + len(errors)) if (len(results) + len(errors)) > 0 else 0
            assert error_rate < 0.1  # Less than 10% error rate
            assert len(results) > total_operations * 0.5  # At least 50% of expected operations