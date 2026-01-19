"""
文件存储管理
"""
import os
import shutil
from typing import Optional, List
from pathlib import Path
import hashlib
import json
from datetime import datetime

from ..config.settings import get_config_manager


class FileStorage:
    """文件存储管理器"""
    
    def __init__(self, base_dir: Optional[str] = None):
        self.config_manager = get_config_manager()
        self.base_dir = Path(base_dir or os.path.join(os.getcwd(), "data"))
        self.ensure_directories()
    
    def ensure_directories(self) -> None:
        """确保必要的目录存在"""
        directories = [
            "tasks",
            "results", 
            "uploads",
            "temp",
            "backups",
            "exports"
        ]
        
        for directory in directories:
            dir_path = self.base_dir / directory
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def get_path(self, relative_path: str) -> Path:
        """获取文件的绝对路径"""
        path = self.base_dir / relative_path
        # Create parent directories if they don't exist
        path.parent.mkdir(parents=True, exist_ok=True)
        return path
    
    def save_file(self, content: bytes, relative_path: str, overwrite: bool = False) -> str:
        """保存文件"""
        file_path = self.get_path(relative_path)
        
        # 确保目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 检查文件是否已存在
        if file_path.exists() and not overwrite:
            raise FileExistsError(f"File already exists: {file_path}")
        
        # 保存文件
        with open(file_path, 'wb') as f:
            f.write(content)
        
        return str(file_path)
    
    def load_file(self, relative_path: str) -> bytes:
        """加载文件"""
        file_path = self.get_path(relative_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'rb') as f:
            return f.read()
    
    def save_text(self, content: str, relative_path: str, overwrite: bool = False) -> str:
        """保存文本文件"""
        return self.save_file(content.encode('utf-8'), relative_path, overwrite)
    
    def load_text(self, relative_path: str) -> str:
        """加载文本文件"""
        content = self.load_file(relative_path)
        return content.decode('utf-8')
    
    def save_json(self, data: dict, relative_path: str, overwrite: bool = False) -> str:
        """保存JSON文件"""
        content = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        return self.save_text(content, relative_path, overwrite)
    
    def load_json(self, relative_path: str) -> dict:
        """加载JSON文件"""
        content = self.load_text(relative_path)
        return json.loads(content)
    
    def file_exists(self, relative_path: str) -> bool:
        """检查文件是否存在"""
        file_path = self.get_path(relative_path)
        return file_path.exists()
    
    def delete_file(self, relative_path: str) -> bool:
        """删除文件"""
        file_path = self.get_path(relative_path)
        
        if file_path.exists():
            file_path.unlink()
            return True
        
        return False
    
    def move_file(self, old_path: str, new_path: str) -> None:
        """移动文件"""
        old_file_path = self.get_path(old_path)
        new_file_path = self.get_path(new_path)
        
        if not old_file_path.exists():
            raise FileNotFoundError(f"Source file not found: {old_file_path}")
        
        # 确保目标目录存在
        new_file_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.move(str(old_file_path), str(new_file_path))
    
    def copy_file(self, source_path: str, dest_path: str, overwrite: bool = False) -> None:
        """复制文件"""
        source_file_path = self.get_path(source_path)
        dest_file_path = self.get_path(dest_path)
        
        if not source_file_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_file_path}")
        
        if dest_file_path.exists() and not overwrite:
            raise FileExistsError(f"Destination file already exists: {dest_file_path}")
        
        # 确保目标目录存在
        dest_file_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.copy2(str(source_file_path), str(dest_file_path))
    
    def get_file_info(self, relative_path: str) -> dict:
        """获取文件信息"""
        file_path = self.get_path(relative_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        stat = file_path.stat()
        
        return {
            "path": str(file_path),
            "relative_path": relative_path,
            "size": stat.st_size,
            "created_at": datetime.fromtimestamp(stat.st_ctime),
            "modified_at": datetime.fromtimestamp(stat.st_mtime),
            "is_file": file_path.is_file(),
            "is_directory": file_path.is_dir(),
            "extension": file_path.suffix.lower()
        }
    
    def list_files(self, directory: str = "", pattern: str = "*") -> List[str]:
        """列出目录中的文件"""
        dir_path = self.get_path(directory)
        
        if not dir_path.exists():
            return []
        
        files = []
        for file_path in dir_path.glob(pattern):
            if file_path.is_file():
                relative_path = str(file_path.relative_to(self.base_dir))
                files.append(relative_path)
        
        return sorted(files)
    
    def calculate_checksum(self, relative_path: str, algorithm: str = "md5") -> str:
        """计算文件校验和"""
        content = self.load_file(relative_path)
        
        if algorithm.lower() == "md5":
            return hashlib.md5(content).hexdigest()
        elif algorithm.lower() == "sha256":
            return hashlib.sha256(content).hexdigest()
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
    
    def cleanup_temp_files(self, max_age_hours: int = 24) -> int:
        """清理临时文件"""
        temp_dir = self.get_path("temp")
        
        if not temp_dir.exists():
            return 0
        
        count = 0
        current_time = datetime.now()
        
        for file_path in temp_dir.rglob("*"):
            if file_path.is_file():
                file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                age_hours = (current_time - file_time).total_seconds() / 3600
                
                if age_hours > max_age_hours:
                    file_path.unlink()
                    count += 1
        
        return count
    
    def get_storage_usage(self) -> dict:
        """获取存储使用情况"""
        total_size = 0
        file_count = 0
        
        for file_path in self.base_dir.rglob("*"):
            if file_path.is_file():
                total_size += file_path.stat().st_size
                file_count += 1
        
        return {
            "total_size": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "file_count": file_count,
            "base_directory": str(self.base_dir)
        }


# 全局文件存储实例
_file_storage: Optional[FileStorage] = None


def get_file_storage() -> FileStorage:
    """获取全局文件存储实例"""
    global _file_storage
    if _file_storage is None:
        _file_storage = FileStorage()
    return _file_storage