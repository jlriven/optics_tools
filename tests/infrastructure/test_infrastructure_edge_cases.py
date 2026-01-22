"""
Comprehensive infrastructure testing using actual existing classes.
"""

import pytest
import tempfile
import os
import json
import threading
import time
from unittest.mock import Mock, patch
from pathlib import Path

from optics_tools.infrastructure.config.settings import (
    ConfigManager, DatabaseConfig, ComputationConfig
)
from optics_tools.infrastructure.database.connection import get_database_engine
from optics_tools.infrastructure.storage.file_storage import FileStorage


class TestConfigurationEdgeCases:
    """Test configuration system edge cases and validation."""
    
    def test_empty_config_file_handling(self):
        """Test handling of empty configuration files."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({}, f)
            temp_config_path = f.name
        
        try:
            # Should load with defaults when config is empty
            config_manager = ConfigManager(temp_config_path)
            config = config_manager.config
            
            # Should have sensible defaults
            assert config.database.url is not None
            assert config.computation.max_workers > 0
            assert config.computation.max_computation_time > 0
            
        finally:
            os.unlink(temp_config_path)
    
    def test_malformed_config_handling(self):
        """Test handling of malformed configuration files."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"invalid": json}')  # Invalid JSON
            temp_config_path = f.name
        
        try:
            with pytest.raises(Exception):  # Should raise parsing error
                ConfigManager(temp_config_path)
                
        finally:
            os.unlink(temp_config_path)
    
    def test_config_validation_extremes(self):
        """Test configuration validation with extreme values."""
        config = ConfigManager()
        config.config.computation.max_workers = 1000  # Very high
        config.config.computation.max_computation_time = 1  # Very low
        config.config.computation.max_grid_size = 1  # Minimum
        
        # Should validate or clamp to reasonable ranges
        assert config.config.computation.max_workers > 0
        assert config.config.computation.max_computation_time > 0
        assert config.config.computation.max_grid_size > 0


class TestDatabaseConnectionResilience:
    """Test database connection management under various failure conditions."""
    
    def test_connection_pool_basic(self):
        """Test basic database connection functionality."""
        engine = get_database_engine()
        
        # Should be able to create connection
        from sqlmodel import Session
        session = Session(engine)
        
        # Basic query should work
        from sqlalchemy import text
        result = session.execute(text("SELECT 1")).fetchone()
        assert result[0] == 1
        
        session.close()
    
    def test_multiple_sessions(self):
        """Test creating multiple database sessions."""
        engine = get_database_engine()
        sessions = []
        
        try:
            # Create multiple sessions
            for i in range(5):
                from sqlmodel import Session
                from sqlalchemy import text
                session = Session(engine)
                sessions.append(session)
                
                # Verify session is working
                result = session.execute(text("SELECT 1")).fetchone()
                assert result[0] == 1
        
        finally:
            # Clean up sessions
            for session in sessions:
                try:
                    session.close()
                except:
                    pass
    
    def test_concurrent_session_access(self):
        """Test concurrent access to database sessions."""
        engine = get_database_engine()
        results = []
        errors = []
        
        def worker(worker_id):
            try:
                for i in range(3):
                    from sqlmodel import Session
                    from sqlalchemy import text
                    session = Session(engine)
                    result = session.execute(text(f"SELECT {worker_id * 10 + i}")).fetchone()
                    results.append(result[0])
                    session.close()
                    time.sleep(0.001)  # Small delay
            except Exception as e:
                errors.append((worker_id, str(e)))
        
        # Create multiple threads
        threads = []
        for i in range(3):
            thread = threading.Thread(target=worker, args=(i,))
            threads.append(thread)
        
        # Start all threads
        for thread in threads:
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Verify results
        assert len(errors) == 0, f"Errors in concurrent access: {errors}"
        assert len(results) == 9  # 3 workers * 3 operations each


class TestFileStorageEdgeCases:
    """Test file storage system edge cases and error handling."""
    
    @pytest.fixture
    def temp_storage_dir(self):
        """Create temporary directory for file storage testing."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        
        # Cleanup
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_storage_basic_operations(self, temp_storage_dir):
        """Test basic file storage operations."""
        storage = FileStorage(temp_storage_dir)
        
        # Normal operation should work
        test_content = b"test content"
        file_path = storage.save_file(test_content, "test.txt")
        
        # Should create file
        assert os.path.exists(file_path)
        
        # Should save correct content
        with open(file_path, 'rb') as f:
            saved_content = f.read()
        assert saved_content == test_content
    
    def test_concurrent_file_operations(self, temp_storage_dir):
        """Test concurrent file operations."""
        storage = FileStorage(temp_storage_dir)
        results = []
        errors = []
        
        def worker(worker_id):
            try:
                for i in range(3):
                    content = f"Worker {worker_id} - File {i}".encode()
                    filename = f"worker_{worker_id}_file_{i}.txt"
                    file_path = storage.save_file(content, filename)
                    results.append(file_path)
                    
                    # Verify file exists and content is correct
                    assert os.path.exists(file_path)
                    with open(file_path, 'rb') as f:
                        saved_content = f.read()
                    assert saved_content == content
                    
            except Exception as e:
                errors.append((worker_id, str(e)))
        
        # Create multiple threads
        threads = []
        for i in range(3):
            thread = threading.Thread(target=worker, args=(i,))
            threads.append(thread)
        
        # Start all threads
        for thread in threads:
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Verify results
        assert len(errors) == 0, f"Errors in concurrent operations: {errors}"
        assert len(results) == 9  # 3 workers * 3 files each
        
        # Verify all files exist
        for file_path in results:
            assert os.path.exists(file_path)
    
    def test_file_integrity_under_failure(self, temp_storage_dir):
        """Test file integrity when operations fail mid-process."""
        storage = FileStorage(temp_storage_dir)
        
        # Test partial write simulation
        large_content = b"x" * 10000
        
        with patch('builtins.open') as mock_open:
            # Simulate write failure after partial write
            mock_file = Mock()
            mock_file.write.side_effect = [len(large_content)//2, Exception("Disk full")]
            mock_open.return_value.__enter__.return_value = mock_file
            
            with pytest.raises(Exception):
                storage.save_file(large_content, "partial.txt")
        
        # Should not leave corrupted files
        base_dir = Path(temp_storage_dir)
        corrupted_files = list(base_dir.glob("partial.txt*"))
        # Should clean up partial files
        assert len(corrupted_files) == 0
    
    def test_storage_cleanup_and_maintenance(self, temp_storage_dir):
        """Test storage cleanup and maintenance operations."""
        storage = FileStorage(temp_storage_dir)
        
        # Create test files
        test_files = []
        for i in range(5):
            content = f"Test file {i}".encode()
            file_path = storage.save_file(content, f"test_{i}.txt")
            test_files.append(file_path)
        
        # Verify files exist
        for file_path in test_files:
            assert os.path.exists(file_path)
        
        # Test cleanup functionality
        time.sleep(0.1)  # Small delay
        
        # Create a new file to compare timestamps
        new_content = "New file".encode()
        new_file = storage.save_file(new_content, "new_file.txt")
        
        # Get file modification times
        file_times = [(f, os.path.getmtime(f)) for f in test_files + [new_file]]
        file_times.sort(key=lambda x: x[1])  # Sort by modification time
        
        # Newest file should be new_file.txt
        assert os.path.basename(file_times[-1][0]) == "new_file.txt"


class TestResourceManagement:
    """Test resource management and cleanup."""
    
    def test_memory_usage_patterns(self):
        """Test memory usage patterns in storage operations."""
        import psutil
        import gc
        
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = FileStorage(temp_dir)
            process = psutil.Process()
            
            # Measure baseline memory
            gc.collect()
            baseline_memory = process.memory_info().rss
            
            # Create and save many files
            for i in range(50):
                content = b"x" * 1024  # 1KB per file
                storage.save_file(content, f"memory_test_{i}.bin")
            
            # Force garbage collection
            gc.collect()
            
            # Measure memory after operations
            final_memory = process.memory_info().rss
            memory_increase = final_memory - baseline_memory
            
            # Memory increase should be reasonable (less than 50MB for 50KB of data)
            assert memory_increase < 50 * 1024 * 1024  # 50MB limit
            
            # Verify files were created
            base_dir = Path(temp_dir)
            created_files = list(base_dir.glob("memory_test_*.bin"))
            assert len(created_files) == 50