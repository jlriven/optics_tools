"""
计算结果缓存管理模块
提供计算结果的缓存功能，减少重复计算和数据库查询
"""

from functools import lru_cache
from typing import Optional, Dict, List, Tuple
from datetime import datetime, timedelta
from uuid import UUID

from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType
from optics_tools.domain.repositories.result_repository import ResultRepository


class CacheConfig:
    """缓存配置"""
    def __init__(
        self,
        max_size: int = 100,
        ttl_seconds: int = 3600,
        enable_cache: bool = True
    ):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.enable_cache = enable_cache


class ComputationResultCache:
    """计算结果缓存管理器"""

    def __init__(
        self,
        repository: ResultRepository,
        config: Optional[CacheConfig] = None
    ):
        self.repository = repository
        self.config = config or CacheConfig()
        self._cache: Dict[str, Tuple[ComputationResult, datetime]] = {}
        self._access_count: Dict[str, int] = {}

    def _generate_cache_key(
        self,
        task_id: str,
        parameters_hash: str,
        grid_size: int,
        result_type: str
    ) -> str:
        """生成缓存键"""
        parts = [
            f"task:{task_id}",
            f"params:{parameters_hash}",
            f"grid:{grid_size}",
            f"type:{result_type}"
        ]
        return ":".join(parts)

    def _is_cache_valid(
        self,
        result: ComputationResult,
        cached_time: datetime
    ) -> bool:
        """检查缓存是否有效"""
        if not self.config.enable_cache:
            return False

        age = datetime.now() - cached_time
        return age.total_seconds() < self.config.ttl_seconds

    def _can_cache_result(
        self,
        result: ComputationResult,
        task_id: str
    ) -> bool:
        """判断结果是否可以缓存"""
        # 检查是否包含大量数组数据（不适合缓存）
        has_array_data = (
            result.wavefront_data is not None or
            result.intensity_data is not None or
            result.phase_data is not None
        )

        if has_array_data:
            return False

        data_size = 0
        if result.metadata and "data_size" in result.metadata:
            try:
                size_str = result.metadata["data_size"]
                if "MB" in size_str:
                    data_size = float(size_str.replace("MB", "")) * 1024 * 1024
                elif "KB" in size_str:
                    data_size = float(size_str.replace("KB", "")) * 1024
            except (ValueError, AttributeError):
                pass

        if data_size > 10 * 1024 * 1024:  # 10MB
            return False

        return True

    def get(
        self,
        task_id: str,
        parameters_hash: str,
        grid_size: int,
        result_type: str,
        force_refresh: bool = False
    ) -> Optional[ComputationResult]:
        """从缓存获取计算结果"""
        # 强制刷新，跳过缓存
        if force_refresh:
            return None

        task_id_str = str(task_id)

        # 生成缓存键
        cache_key = self._generate_cache_key(task_id_str, parameters_hash, grid_size, result_type)

        # 检查缓存中是否存在
        if cache_key in self._cache:
            result, cached_time = self._cache[cache_key]

            # 检查是否过期
            if self._is_cache_valid(result, cached_time):
                # 更新访问计数
                self._access_count[cache_key] += 1
                return result
            else:
                # 缓存过期，移除
                del self._cache[cache_key]
                if cache_key in self._access_count:
                    del self._access_count[cache_key]

        # 缓存未命中或过期，从数据库查询
        result = self.repository.find_by_id(UUID(task_id_str))
        if result:
            self.put(result, task_id_str, parameters_hash, grid_size, result_type)
        return result

    def put(
        self,
        result: ComputationResult,
        task_id: str,
        parameters_hash: str,
        grid_size: int,
        result_type: str
    ) -> None:
        """缓存计算结果"""
        if not self.config.enable_cache:
            return

        if not self._can_cache_result(result, task_id):
            return

        cache_key = self._generate_cache_key(task_id, parameters_hash, grid_size, result_type)

        self._cache[cache_key] = (result, datetime.now())
        self._access_count[cache_key] = 0

        # 检查缓存大小，如果超出限制则清理
        if len(self._cache) > self.config.max_size:
            self._evict_oldest()

    def invalidate(
        self,
        task_id: Optional[str] = None,
        parameters_hash: Optional[str] = None,
        grid_size: Optional[int] = None,
        result_type: Optional[str] = None
    ) -> int:
        """使指定任务的缓存失效"""
        count = 0

        for key in list(self._cache.keys()):
            match = True

            if task_id and f"task:{task_id}:" not in key:
                match = False
            if parameters_hash and f":params:{parameters_hash}:" not in key:
                match = False
            if grid_size and f":grid:{grid_size}:" not in key:
                match = False
            if result_type and f":type:{result_type}" not in key:
                match = False

            if match:
                del self._cache[key]
                if key in self._access_count:
                    del self._access_count[key]
                count += 1

        return count

    def invalidate_task(self, task_id: str) -> int:
        """使指定任务的所有缓存失效"""
        return self._invalidate_by_prefix(f"task:{task_id}:")

    def clear(self) -> int:
        """清空所有缓存"""
        count = len(self._cache)
        self._cache.clear()
        self._access_count.clear()
        return count

    def _evict_oldest(self) -> None:
        """淘汰最旧的缓存条目"""
        if not self._cache:
            return

        oldest_key = min(self._cache.items(), key=lambda x: x[1][1])[0]

        del self._cache[oldest_key]
        if oldest_key in self._access_count:
            del self._access_count[oldest_key]

    def get_statistics(self) -> Dict[str, any]:
        """获取缓存统计信息"""
        return {
            "cache_size": len(self._cache),
            "max_size": self.config.max_size,
            "total_accesses": sum(self._access_count.values()),
            "hit_rate": self._calculate_hit_rate(),
            "oldest_cache": min(
                (datetime.now() - t[1]).total_seconds()
                for t in self._cache.values()
            ) if self._cache else 0
        }

    def _calculate_hit_rate(self) -> float:
        """计算缓存命中率"""
        total = sum(self._access_count.values())
        if total == 0:
            return 0.0

        hits = sum(1 for count in self._access_count.values() if count > 1)
        return hits / total

    def _invalidate_by_prefix(self, prefix: str) -> int:
        """使指定前缀的缓存失效"""
        count = 0
        for key in list(self._cache.keys()):
            if key.startswith(prefix):
                del self._cache[key]
                if key in self._access_count:
                    del self._access_count[key]
                count += 1
        return count
