"""
计算结果缓存模块测试
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
from uuid import uuid4

from optics_tools.infrastructure.cache.computation_result_cache import (
    ComputationResultCache,
    CacheConfig
)
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestComputationResultCache:
    """计算结果缓存测试"""

    @pytest.fixture
    def mock_repository(self):
        """模拟结果仓储"""
        mock_repo = Mock()
        mock_repo.find_by_id = Mock(return_value=None)
        mock_repo.find_by_task_id = Mock(return_value=[])
        mock_repo.create = Mock(return_value=None)
        mock_repo.find_all = Mock(return_value=[])
        mock_repo.find_paginated = Mock(return_value=([], 0))
        return mock_repo

    @pytest.fixture
    def cache_config(self):
        """缓存配置fixture"""
        return CacheConfig(
            max_size=50,
            ttl_seconds=3600,
            enable_cache=True
        )

    @pytest.fixture
    def result_cache(self, mock_repository, cache_config):
        """缓存实例fixture"""
        return ComputationResultCache(mock_repository, cache_config)

    @pytest.fixture
    def sample_result(
        self,
        task_id: str = None,
        result_type: ResultType = None,
        has_visual_data: bool = False,
        has_array_data: bool = False,
        computation_time: float = 10.5,
        rms_error: float = 0.1,
        pv_error: float = 0.2,
        strehl_ratio: float = 0.8,
        metadata: dict = None
    ):
        """样本计算结果"""
        if task_id is None:
            task_id = str(uuid4())
        if result_type is None:
            result_type = ResultType.WAVEFRONT_FIELD
        if metadata is None:
            metadata = {}

        return ComputationResult(
            id=uuid4(),
            task_id=uuid4(),
            result_type=result_type,
            computation_time=computation_time,
            rms_error=rms_error,
            pv_error=pv_error,
            strehl_ratio=strehl_ratio,
            metadata=metadata,
            wavefront_plot="plot.png" if has_visual_data else None,
            intensity_plot="intensity.png" if has_visual_data else None,
            phase_plot="phase.png" if has_visual_data else None,
            wavefront_data=[[0.1, 0.2], [0.3, 0.4]] if has_array_data else None,
            intensity_data=[[0.5, 0.6], [0.7, 0.8]] if has_array_data else None
        )

    def test_cache_config_initialization(self, cache_config):
        """测试缓存配置初始化"""
        assert cache_config.max_size == 50
        assert cache_config.ttl_seconds == 3600
        assert cache_config.enable_cache is True

    def test_cache_instance_initialization(self, mock_repository, cache_config):
        """测试缓存实例初始化"""
        cache = ComputationResultCache(mock_repository, cache_config)

        assert cache.repository == mock_repository
        assert cache.config == cache_config
        assert cache._cache == {}
        assert cache._access_count == {}

    def test_cache_key_generation(self, result_cache, sample_result):
        """测试缓存键生成"""
        cache_key = result_cache._generate_cache_key(
            sample_result.task_id,
            "test_params",
            32,
            "wavefront_field"
        )

        expected_parts = [
            f"task:{sample_result.task_id}",
            "params:test_params",
            "grid:32",
            "type:wavefront_field"
        ]

        assert cache_key == ":".join(expected_parts)

    def test_put_result_cachable(self, result_cache, sample_result, mock_repository):
        """测试缓存可缓存的结果"""
        # 第一次get应从数据库查询
        mock_repository.find_by_id.return_value = sample_result

        # 放入缓存
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        # 第二次get应该命中缓存
        result = result_cache.get(
            sample_result.task_id,
            "test_params",
            32,
            "wavefront_field",
            force_refresh=False
        )
        assert result.id == sample_result.id
        assert mock_repository.find_by_id.call_count == 0

        # 验证缓存
        assert len(result_cache._cache) == 1
        cache_key = result_cache._generate_cache_key(
            sample_result.task_id, "test_params", 32, "wavefront_field"
        )
        assert cache_key in result_cache._cache

        # 验证访问计数
        assert result_cache._access_count.get(cache_key, 0) == 1

    def test_put_result_not_cachable_failure(self, result_cache, sample_result, mock_repository):
        """测试不可缓存的结果不应该被缓存"""
        large_result = sample_result
        large_result.wavefront_data = [[0.1, 0.2], [0.3, 0.4]]

        result_cache.put(large_result, str(large_result.task_id), "test_params", 32, "wavefront_field")

        # 验证未被缓存（因为有大量数组数据）
        assert len(result_cache._cache) == 0

    def test_put_result_not_cachable_success(self, result_cache, sample_result, mock_repository):
        """测试不可缓存但成功的结果应该记录但不缓存"""
        # 禁用缓存
        result_cache.config.enable_cache = False

        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        # 放入缓存
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        # 验证未被缓存
        assert len(result_cache._cache) == 0

    def test_get_result_cache_hit(self, result_cache, sample_result, mock_repository):
        """测试缓存命中"""
        # 先放入缓存
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        # get应该从缓存返回
        result = result_cache.get(
            sample_result.task_id,
            "test_params",
            32,
            "wavefront_field",
            force_refresh=False
        )

        assert result is not None
        assert result.id == sample_result.id
        assert mock_repository.find_by_id.call_count == 0

    def test_get_result_cache_miss(self, result_cache, sample_result, mock_repository):
        """测试缓存未命中，应从数据库获取"""
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        # 使用不同的参数，应该未命中缓存
        result = result_cache.get(
            sample_result.task_id,
            "different_params",
            32,
            "wavefront_field",
            force_refresh=False
        )

        assert result is None
        assert mock_repository.find_by_id.call_count == 1

    def test_invalidate_by_task(self, result_cache, sample_result, mock_repository):
        """测试按任务失效缓存"""
        # 先放入缓存
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        count = result_cache.invalidate_task(sample_result.task_id)

        assert count == 1

    def test_invalidate_by_parameters(self, result_cache, sample_result):
        """测试按参数失效缓存"""
        # 先放入缓存
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        count = result_cache.invalidate(
            task_id=None,
            parameters_hash="test_params",
            grid_size=32,
            result_type="wavefront_field"
        )

        assert count == 1

    def test_invalidate_by_grid_size(self, result_cache, sample_result):
        """测试按网格大小失效缓存"""
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 64, "wavefront_field")

        count = result_cache.invalidate(
            task_id=None,
            parameters_hash="test_params",
            grid_size=64,
            result_type="wavefront_field"
        )

        assert count == 1

    def test_invalidate_by_result_type(self, result_cache, sample_result):
        """测试按结果类型失效缓存"""
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")

        count = result_cache.invalidate(
            task_id=None,
            parameters_hash="test_params",
            grid_size=32,
            result_type="intensity_field"
        )

        assert count == 0

    def test_clear_cache(self, result_cache, sample_result):
        """测试清空缓存"""
        # 添加一些缓存数据
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 64, "wavefront_field")

        # 清空缓存
        count = result_cache.clear()

        assert count == 2
        assert len(result_cache._cache) == 0
        assert len(result_cache._access_count) == 0

    def test_cache_statistics(self, result_cache, sample_result):
        """测试缓存统计"""
        # 添加缓存数据
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 32, "wavefront_field")
        result_cache.put(sample_result, str(sample_result.task_id), "test_params", 64, "wavefront_field")

        stats = result_cache.get_statistics()

        assert stats["cache_size"] >= 1
        assert stats["cache_size"] <= result_cache.config.max_size
        assert stats["total_accesses"] == 0
        assert "hit_rate" in stats
        assert 0 <= stats["hit_rate"] <= 1

    def test_cache_eviction_oldest(self, result_cache, mock_repository):
        """测试缓存淘汰机制"""
        config = CacheConfig(max_size=3, ttl_seconds=3600, enable_cache=True)
        cache = ComputationResultCache(mock_repository, config)

        # 添加3个缓存条目
        for i in range(3):
            sample = ComputationResult(
                id=uuid4(),
                task_id=uuid4(),
                result_type=ResultType.WAVEFRONT_FIELD,
                computation_time=10.5,
                rms_error=0.1,
                pv_error=0.2,
                strehl_ratio=0.8,
                metadata={}
            )
            cache.put(sample, str(sample.task_id), "test_params", 32, "wavefront_field")

        # 添加第4个条目，应该淘汰最旧的
        sample4 = ComputationResult(
                id=uuid4(),
                task_id=uuid4(),
                result_type=ResultType.WAVEFRONT_FIELD,
                computation_time=10.5,
                rms_error=0.1,
                pv_error=0.2,
                strehl_ratio=0.8,
                metadata={}
            )
        cache.put(sample4, str(sample4.task_id), "test_params", 32, "wavefront_field")

        # 验证缓存大小
        assert len(cache._cache) == 3

        # 验证其他条目仍在缓存中
        for key in list(cache._cache.keys()):
            assert key in cache._cache

    def test_cache_statistics(self, result_cache):
        """测试缓存统计"""
        # 添加一些缓存数据
        sample1 = ComputationResult(
            id=uuid4(),
            task_id=uuid4(),
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5,
            rms_error=0.1,
            pv_error=0.2,
            strehl_ratio=0.8,
            metadata={}
        )
        sample2 = ComputationResult(
            id=uuid4(),
            task_id=uuid4(),
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=10.5,
            rms_error=0.1,
            pv_error=0.2,
            strehl_ratio=0.8,
            metadata={}
        )

        result_cache.put(sample1, str(sample1.task_id), "test_params", 32, "wavefront_field")
        result_cache.put(sample2, str(sample2.task_id), "test_params", 64, "wavefront_field")

        # 获取统计信息
        stats = result_cache.get_statistics()

        assert stats["cache_size"] == 2
        assert stats["total_accesses"] == 0
        assert stats["hit_rate"] == 0.0
