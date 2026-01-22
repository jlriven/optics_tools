"""
文件存储基础设施测试
"""
import pytest
import tempfile
import os
import json
import shutil
from pathlib import Path

from optics_tools.infrastructure.storage.file_storage import FileStorage


class TestFileStorage:
    """文件存储类测试"""

    @pytest.fixture
    def temp_dir(self):
        """临时目录fixture"""
        temp_path = tempfile.mkdtemp()
        yield temp_path
        shutil.rmtree(temp_path)

    @pytest.fixture
    def file_storage(self, temp_dir):
        """FileStorage fixture"""
        return FileStorage(base_dir=temp_dir)

    def test_file_storage_initialization(self, temp_dir):
        """测试FileStorage初始化"""
        storage = FileStorage(base_dir=temp_dir)

        assert storage.base_dir == Path(temp_dir)
        assert (Path(temp_dir) / "tasks").exists()
        assert (Path(temp_dir) / "results").exists()
        assert (Path(temp_dir) / "temp").exists()

    def test_save_and_load_file(self, file_storage):
        """测试保存和加载文件"""
        content = b"Hello, World!"
        path = "test/file.txt"

        # 保存文件
        saved_path = file_storage.save_file(content, path)
        assert Path(saved_path).as_posix().endswith("test/file.txt")

        # 验证文件存在
        assert file_storage.file_exists(path)

        # 加载文件
        loaded_content = file_storage.load_file(path)
        assert loaded_content == content

    def test_save_file_overwrite(self, file_storage):
        """测试覆盖保存文件"""
        content1 = b"First content"
        content2 = b"Second content"
        path = "test.txt"

        # 保存第一个文件
        file_storage.save_file(content1, path)

        # 尝试覆盖，应该失败
        with pytest.raises(FileExistsError):
            file_storage.save_file(content2, path)

        # 使用overwrite=True
        saved_path = file_storage.save_file(content2, path, overwrite=True)
        loaded_content = file_storage.load_file(path)
        assert loaded_content == content2

    def test_save_and_load_text(self, file_storage):
        """测试保存和加载文本文件"""
        content = "Hello, 世界!"
        path = "test/text.txt"

        # 保存文本
        saved_path = file_storage.save_text(content, path)
        assert "test/text.txt" in saved_path or saved_path.replace("\\", "/").endswith("test/text.txt")

        # 加载文本
        loaded_content = file_storage.load_text(path)
        assert loaded_content == content

    def test_save_and_load_json(self, file_storage):
        """测试保存和加载JSON文件"""
        data = {"name": "test", "value": 42, "items": [1, 2, 3]}
        path = "test/data.json"

        # 保存JSON
        saved_path = file_storage.save_json(data, path)
        assert saved_path.replace("\\", "/").endswith("test/data.json")

        # 加载JSON
        loaded_data = file_storage.load_json(path)
        assert loaded_data == data

    def test_file_exists(self, file_storage):
        """测试文件存在检查"""
        content = b"test content"
        path = "test/exists.txt"
        nonexistent_path = "test/nonexistent.txt"

        # 保存文件
        file_storage.save_file(content, path)

        # 检查存在
        assert file_storage.file_exists(path)
        assert not file_storage.file_exists(nonexistent_path)

    def test_delete_file(self, file_storage):
        """测试删除文件"""
        content = b"content to delete"
        path = "test/delete.txt"

        # 保存文件
        file_storage.save_file(content, path)
        assert file_storage.file_exists(path)

        # 删除文件
        result = file_storage.delete_file(path)
        assert result is True
        assert not file_storage.file_exists(path)

        # 删除不存在的文件
        result = file_storage.delete_file("nonexistent.txt")
        assert result is False

    def test_move_file(self, file_storage):
        """测试移动文件"""
        content = b"content to move"
        source_path = "source/file.txt"
        dest_path = "dest/moved.txt"

        # 保存源文件
        file_storage.save_file(content, source_path)
        assert file_storage.file_exists(source_path)

        # 移动文件
        file_storage.move_file(source_path, dest_path)

        # 验证移动结果
        assert not file_storage.file_exists(source_path)
        assert file_storage.file_exists(dest_path)

        loaded_content = file_storage.load_file(dest_path)
        assert loaded_content == content

    def test_copy_file(self, file_storage):
        """测试复制文件"""
        content = b"content to copy"
        source_path = "source/copy.txt"
        dest_path = "dest/copied.txt"

        # 保存源文件
        file_storage.save_file(content, source_path)
        assert file_storage.file_exists(source_path)

        # 复制文件
        file_storage.copy_file(source_path, dest_path)

        # 验证复制结果
        assert file_storage.file_exists(source_path)  # 源文件仍然存在
        assert file_storage.file_exists(dest_path)

        loaded_content = file_storage.load_file(dest_path)
        assert loaded_content == content

    def test_copy_file_overwrite(self, file_storage):
        """测试复制文件覆盖"""
        content1 = b"original content"
        content2 = b"new content"
        source_path = "source.txt"
        dest_path = "dest.txt"

        # 创建源文件和目标文件
        file_storage.save_file(content1, source_path)
        file_storage.save_file(content2, dest_path)

        # 不允许覆盖时应该失败
        with pytest.raises(FileExistsError):
            file_storage.copy_file(source_path, dest_path, overwrite=False)

        # 允许覆盖
        file_storage.copy_file(source_path, dest_path, overwrite=True)
        loaded_content = file_storage.load_file(dest_path)
        assert loaded_content == content1

    def test_get_file_info(self, file_storage):
        """测试获取文件信息"""
        content = b"test content for info"
        path = "info/test.txt"

        # 保存文件
        file_storage.save_file(content, path)

        # 获取文件信息
        info = file_storage.get_file_info(path)

        assert info is not None
        assert "path" in info
        assert info["is_file"] is True
        assert info["extension"] == ".txt"
        assert info["size"] == len(content)
        assert info["is_file"] is True
        assert info["is_directory"] is False

    def test_list_files(self, file_storage):
        """测试列出文件"""
        # 保存多个文件
        file_storage.save_file(b"content1", "root_file.txt")
        file_storage.save_file(b"content2", "dir1/file1.txt")
        file_storage.save_file(b"content3", "dir1/file2.txt")

        # 列出根目录文件
        root_files = file_storage.list_files()
        assert len(root_files) >= 1
        assert "root_file.txt" in root_files

        # 列出特定目录的文件
        dir1_files = file_storage.list_files("dir1")
        assert len(dir1_files) >= 2
        assert any("file1.txt" in f for f in dir1_files)
        assert any("file2.txt" in f for f in dir1_files)

    def test_calculate_checksum(self, file_storage):
        """测试计算校验和"""
        content = b"checksum test content"
        path = "checksum/test.txt"

        # 保存文件
        file_storage.save_file(content, path)

        # 计算MD5校验和
        md5_hash = file_storage.calculate_checksum(path, "md5")
        assert len(md5_hash) == 32  # MD5 is 32 characters
        assert md5_hash.isalnum()

        # 计算SHA256校验和
        sha256_hash = file_storage.calculate_checksum(path, "sha256")
        assert len(sha256_hash) == 64  # SHA256 is 64 characters
        assert sha256_hash.isalnum()

    def test_cleanup_temp_files(self, file_storage):
        """测试清理临时文件"""
        # 在temp目录创建一些文件
        temp_file1 = "temp/old_file1.txt"
        temp_file2 = "temp/old_file2.txt"
        temp_file3 = "temp/new_file.txt"

        file_storage.save_file(b"old content 1", temp_file1)
        file_storage.save_file(b"old content 2", temp_file2)
        file_storage.save_file(b"new content", temp_file3)

        # 清理所有临时文件（max_age_hours=0表示清理所有）
        cleaned_count = file_storage.cleanup_temp_files(max_age_hours=0)

        # 应该清理了所有文件
        assert cleaned_count >= 3

    def test_get_storage_usage(self, file_storage):
        """测试获取存储使用情况"""
        # 保存一些文件
        file_storage.save_file(b"content1", "usage/file1.txt")
        file_storage.save_file(b"content2", "usage/file2.txt")

        # 获取存储使用情况
        usage = file_storage.get_storage_usage()

        assert "total_size" in usage
        assert "total_size_mb" in usage
        assert "file_count" in usage
        assert "base_directory" in usage
        assert usage["file_count"] >= 2
        assert usage["total_size"] > 0

    def test_get_path(self, file_storage):
        """测试获取路径"""
        relative_path = "test/path/file.txt"
        full_path = file_storage.get_path(relative_path)

        expected_path = file_storage.base_dir / relative_path
        assert full_path == expected_path