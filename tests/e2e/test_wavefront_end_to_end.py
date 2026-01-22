"""
波前计算端到端测试 - 高斯分布Fresnel衍射
"""

import pytest
import tempfile
import os
import json
import time
import numpy as np
from datetime import datetime, timezone
from uuid import uuid4

from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.infrastructure.repositories.result_repository_impl import ResultRepositoryImpl
from optics_tools.infrastructure.database.connection import DatabaseManager, get_database_engine
from optics_tools.service.task_service import TaskService
from optics_tools.service.computation_service import ComputationService
from optics_tools.computation.engine_registry import get_engine_registry
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestWavefrontEndToEnd:
    """波前计算端到端测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        
        # 初始化数据库和仓储
        self.db_manager = DatabaseManager(f'sqlite:///{self.db_path}')
        self.task_repo = TaskRepositoryImpl(self.db_manager)
        self.result_repo = ResultRepositoryImpl(self.db_manager)
        
        # 初始化服务
        self.task_service = TaskService(self.task_repo)
        self.engine_registry = get_engine_registry()
        self.computation_service = ComputationService(
            self.task_repo,
            self.result_repo,
            self.engine_registry
        )
    
    def teardown_method(self):
        """清理测试环境"""
        try:
            self.temp_db.close()
            if os.path.exists(self.db_path):
                os.unlink(self.db_path)
        except:
            pass
    
    def create_gaussian_wavefront_task(self, title_suffix=""):
        """创建高斯分布波前计算任务"""
        task_title = f"高斯Fresnel衍射计算{title_suffix}"
        task_desc = "测试高斯光束通过Fresnel衍射的光场分布计算"
        
        # 高斯波前参数
        parameters = {
            "wavelength": 632.8,  # nm (红光)
            "aperture_diameter": 10.0,  # mm
            "focal_length": 100.0,  # mm
            "grid_size": 64,  # 64x64网格
            "zernike_coefficients": [0.0],  # 纯高斯，无像差
            "distance": 100.0,  # mm (传播距离)
            "output_type": "intensity_phase"  # 输出强度和相位
        }
        
        task = Task(
            title=task_title,
            description=task_desc,
            task_type=TaskType.WAVEFRONT,
            priority=Priority.MEDIUM,
            parameters=parameters
        )
        
        return self.task_service.create_task(task)
    
    def test_gaussian_fresnel_basic_workflow(self):
        """测试高斯Fresnel衍射基本工作流"""
        # 1. 创建高斯波前任务
        task = self.create_gaussian_wavefront_task("基础工作流")
        
        # 2. 启动任务
        self.task_service.start_task(task.id)
        
        # 3. 提交计算
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        assert computation_id is not None, "计算ID不应为空"
        
        # 4. 等待计算完成
        max_wait_time = 30
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status = self.computation_service.get_computation_status(computation_id)
            
            if status == "completed":
                break
            elif status == "failed":
                pytest.fail("计算失败")
            elif status == "not_found":
                pytest.fail("计算未找到")
            elif status == "cancelled":
                pytest.fail("计算被取消")
                
            time.sleep(0.5)
        else:
            pytest.fail("计算超时")
        
        # 5. 验证计算结果
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None, "计算结果不应为空"
        assert result.task_id == task.id, "结果任务ID不匹配"
        assert result.result_type == ResultType.STATISTICS, "结果类型应为统计"
        
        # 6. 验证计算时间和性能
        assert result.computation_time is not None, "计算时间不应为空"
        assert result.computation_time < 30.0, "计算时间应在30秒内"
        
        print(f"✅ 高斯Fresnel计算完成，用时: {result.computation_time:.2f}秒")
        return result
    
    def test_gaussian_with_aberrations_workflow(self):
        """测试带像差的高斯Fresnel衍射"""
        # 创建带像差的任务
        task = self.create_gaussian_wavefront_task("带像差")
        
        # 添加像差参数
        task.parameters["zernike_coefficients"] = [
            0.1,  # 离焦
            -0.05,  # 像散
            0.02   # 三叶像差
        ]
        
        # 更新任务
        self.task_service.update_task(task)
        
        # 启动并计算
        self.task_service.start_task(task.id)
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        # 等待完成
        max_wait_time = 45
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status = self.computation_service.get_computation_status(computation_id)
            if status == "completed":
                break
            elif status in ["failed", "cancelled"]:
                pytest.fail(f"计算失败或取消: {status}")
            time.sleep(0.5)
        else:
            pytest.fail("带像差计算超时")
        
        # 验证结果
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None, "带像差计算结果不应为空"
        
        # 验证像差相关指标
        if hasattr(result, 'rms_error') and result.rms_error:
            assert result.rms_error > 0, "RMS误差应大于0"
        
        print(f"✅ 带像差高斯Fresnel计算完成，RMS误差: {result.rms_error:.3f}")
        return result
    
    def test_multiple_concurrent_computations(self):
        """测试并发波前计算"""
        tasks = []
        computation_ids = []
        
        # 创建多个任务
        for i in range(3):
            task = self.create_gaussian_wavefront_task(f"并发{i}")
            self.task_service.start_task(task.id)
            computation_id = self.computation_service.submit_computation(
                task.id,
                task.parameters,
                "wavefront"
            )
            tasks.append(task)
            computation_ids.append(computation_id)
        
        # 等待所有计算完成
        max_wait_time = 60
        start_time = time.time()
        completed_count = 0
        
        while completed_count < 3 and (time.time() - start_time) < max_wait_time:
            completed_count = 0
            for comp_id in computation_ids:
                status = self.computation_service.get_computation_status(comp_id)
                if status == "completed":
                    completed_count += 1
            
            if completed_count == 3:
                break
            time.sleep(1.0)
        
        # 验证所有计算完成
        assert completed_count == 3, f"只有{completed_count}/3个计算完成"
        
        # 验证所有结果
        for i, comp_id in enumerate(computation_ids):
            result = self.computation_service.get_computation_result(comp_id)
            assert result is not None, f"计算{i}结果不应为空"
            assert result.task_id == tasks[i].id, f"计算{i}任务ID不匹配"
        
        print(f"✅ 并发波前计算完成，{completed_count}/3个计算成功")
    
    def test_computation_progress_tracking(self):
        """测试计算进度跟踪"""
        task = self.create_gaussian_wavefront_task("进度跟踪")
        progress_updates = []
        
        def progress_callback(progress, message=""):
            progress_updates.append((progress, message))
            print(f"进度: {progress}% - {message}")
        
        # 启动并计算
        self.task_service.start_task(task.id)
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront",
            progress_callback=progress_callback
        )
        
        # 等待完成
        max_wait_time = 30
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status = self.computation_service.get_computation_status(computation_id)
            if status == "completed":
                break
            time.sleep(0.5)
        else:
            pytest.fail("进度跟踪计算超时")
        
        # 验证进度更新
        assert len(progress_updates) > 0, "应该有进度更新"
        
        # 验证最终进度为100%
        final_progresses = [p[0] for p in progress_updates]
        assert any(p >= 95 for p in final_progresses), "最终进度应达到95%以上"
        
        print(f"✅ 进度跟踪测试完成，共{len(progress_updates)}次更新")
    
    def test_computation_statistics_and_quality_metrics(self):
        """测试计算统计和质量指标"""
        task = self.create_gaussian_wavefront_task("质量指标")
        
        # 启动并计算
        self.task_service.start_task(task.id)
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        # 等待完成
        max_wait_time = 40
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status = self.computation_service.get_computation_status(computation_id)
            if status == "completed":
                break
            time.sleep(0.5)
        else:
            pytest.fail("质量指标计算超时")
        
        # 获取详细结果
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None, "质量指标结果不应为空"
        
        # 验证统计数据
        stats = self.computation_service.get_computation_statistics()
        assert stats is not None, "计算统计不应为空"
        assert stats["total_computations"] >= 1, "总计算数应至少为1"
        assert stats["completed_computations"] >= 1, "完成计算数应至少为1"
        
        # 验证计算时间统计
        if stats["average_computation_time"]:
            assert stats["average_computation_time"] > 0, "平均计算时间应大于0"
            assert stats["average_computation_time"] <= 60, "平均计算时间应合理"
        
        # 验证结果质量指标
        assert result.created_at is not None, "创建时间不应为空"
        
        if hasattr(result, 'metadata') and result.metadata:
            metadata = result.metadata
            # 验证必要的元数据字段
            if isinstance(metadata, dict):
                assert "computation_time" in metadata or "computation_time" in str(metadata), "元数据应包含计算时间"
        
        print(f"✅ 质量指标测试完成，平均计算时间: {stats.get('average_computation_time', 'N/A')}")
    
    def test_large_grid_computation(self):
        """测试大网格波前计算"""
        # 创建大网格任务（可能需要较长时间）
        task = self.create_gaussian_wavefront_task("大网格")
        task.parameters["grid_size"] = 128  # 128x128网格
        
        # 启动并计算
        self.task_service.start_task(task.id)
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        # 等待完成（允许更长时间）
        max_wait_time = 90
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status = self.computation_service.get_computation_status(computation_id)
            if status == "completed":
                break
            elif status == "failed":
                pytest.fail("大网格计算失败")
            time.sleep(2.0)  # 大网格计算需要更长时间检查
        else:
            pytest.fail("大网格计算超时")
        
        # 验证大网格结果
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None, "大网格计算结果不应为空"
        
        # 验证计算时间合理性
        if result.computation_time:
            assert result.computation_time > 10, "大网格计算时间应明显更长"
        
        print(f"✅ 大网格计算完成，用时: {result.computation_time:.2f}秒")
    
    def test_computation_cancellation(self):
        """测试计算取消功能"""
        task = self.create_gaussian_wavefront_task("可取消")
        
        # 启动任务
        self.task_service.start_task(task.id)
        
        # 提交计算（使用大网格确保有时间取消）
        task.parameters["grid_size"] = 256
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        # 短暂等待
        time.sleep(1.0)
        
        # 取消计算
        cancel_result = self.computation_service.cancel_computation(computation_id)
        assert cancel_result is True, "计算取消应成功"
        
        # 等待状态更新
        time.sleep(2.0)
        status = self.computation_service.get_computation_status(computation_id)
        assert status == "cancelled", f"状态应为cancelled，实际为{status}"
        
        print("✅ 计算取消功能测试完成")
    
    def test_result_data_integrity(self):
        """测试结果数据完整性"""
        task = self.create_gaussian_wavefront_task("数据完整性")
        
        # 启动并计算
        self.task_service.start_task(task.id)
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        # 等待完成
        max_wait_time = 35
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status = self.computation_service.get_computation_status(computation_id)
            if status == "completed":
                break
            time.sleep(0.5)
        else:
            pytest.fail("数据完整性计算超时")
        
        # 验证结果完整性
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None, "结果不应为空"
        assert result.id is not None, "结果ID不应为空"
        assert str(result.id) == computation_id, "结果ID应匹配计算ID"
        assert result.task_id == task.id, "结果任务ID应匹配"
        assert result.created_at is not None, "创建时间不应为空"
        
        # 验证结果类型
        assert result.result_type == ResultType.STATISTICS, "结果类型应为统计"
        
        print("✅ 结果数据完整性测试完成")