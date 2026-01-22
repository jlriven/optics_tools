"""
高斯分布波前Fresnel衍射端到端测试
测试完整的工作流：任务创建 -> 计算提交 -> 状态查询 -> 结果获取 -> 图片生成
"""

import pytest
import tempfile
import os
import time
import base64
from datetime import datetime, timezone
from uuid import uuid4

from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.infrastructure.repositories.result_repository_impl import ResultRepositoryImpl
from optics_tools.infrastructure.database.connection import DatabaseManager
from optics_tools.service.task_service import TaskService
from optics_tools.service.computation_service import ComputationService
from optics_tools.computation.engine_registry import get_engine_registry
from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.entities.computation_result import ComputationResult
from optics_tools.domain.entities.result_type import ResultType


class TestGaussianWavefrontFresnelEndToEnd:
    """高斯分布波前Fresnel衍射端到端测试类"""
    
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
        # 高斯分布的Fresnel衍射参数
        parameters = {
            "wavelength": 632.8,          # nm (红光)
            "aperture_diameter": 10.0,    # mm (孔径直径)
            "focal_length": 100.0,        # mm (焦距)
            "grid_size": 64,              # 64x64网格
            "zernike_coefficients": [0.0],  # 纯高斯，无像差
            "distance": 100.0,            # mm (传播距离)
            "output_type": "intensity_phase"  # 输出强度和相位
        }
        
        task = Task(
            title=f"高斯Fresnel衍射计算{title_suffix}",
            description=f"测试高斯分布波前通过Fresnel衍射的光场分布{title_suffix}",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.MEDIUM,
            parameters=parameters,
            tags=["光学", "衍射", "高斯", "Fresnel"]
        )
        
        return self.task_service.create_task(
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            priority=task.priority,
            tags=task.tags,
            parameters=task.parameters
        )
    
    def test_gaussian_fresnel_complete_workflow(self):
        """测试高斯Fresnel衍射完整工作流"""
        # 1. 创建高斯波前任务
        task = self.create_gaussian_wavefront_task("完整工作流")
        assert task.id is not None
        assert task.status == Status.PENDING
        
        # 调试：检查Task对象内容
        print(f"DEBUG: Task object content:")
        print(f"   Task ID: {task.id}")
        print(f"   Task title: {task.title}")
        print(f"   Task status: {task.status}")
        print(f"   Task parameters: {task.parameters}")
        print(f"   Task parameters type: {type(task.parameters)}")
        print(f"   Task parameters keys: {list(task.parameters.keys()) if task.parameters else 'None'}")
        
        assert task.parameters is not None, "Task parameters should not be None"
        assert "wavelength" in task.parameters, f"Parameters should contain 'wavelength', got {list(task.parameters.keys()) if task.parameters else 'None'}"
        assert task.parameters["wavelength"] == 632.8
        
        # 2. 启动任务
        started_task = self.task_service.start_task(task.id)
        assert started_task.status == Status.IN_PROGRESS
        assert started_task.started_at is not None
        
        # 3. 提交计算（传递所有必需参数）
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront",
            progress_callback=progress_wrapper
        )
        assert computation_id is not None
        
        # 4. 等待计算完成（轮询状态）
        def progress_wrapper(progress: float, message: Optional[str] = None):
            """进度回调包装器"""
            if progress:
                print(f"进度: {progress:.1f}% - {message or ''}")
        
        progress_callback = progress_wrapper  # 使用定义的进度回调
        
        max_wait_time = 60
        start_time = time.time()
        computation_completed = False
        
        while (time.time() - start_time) < max_wait_time and not computation_completed:
            status_info = self.computation_service.get_computation_status(computation_id)
            status = status_info.get("status", "unknown")
            
            if status == "completed":
                computation_completed = True
                print(f"✅ 计算完成，用时: {time.time() - start_time:.2f}秒")
                break
            elif status == "failed":
                pytest.fail(f"计算失败: {status_info}")
                break
            elif status == "running":
                print(f"⏳ 计算进行中...")
                time.sleep(1)
            else:
                print(f"❓ 未知状态: {status}")
                time.sleep(0.5)
        
        assert computation_completed, "计算未在预期时间内完成"
        
        # 5. 完成任务
        completed_task = self.task_service.complete_task(
            task.id, 
            computation_time=time.time() - start_time
        )
        assert completed_task.status == Status.COMPLETED
        assert completed_task.completed_at is not None
        
        # 6. 获取计算结果
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None
        assert result.task_id == task.id
        assert result.result_type == ResultType.STATISTICS
        assert result.computation_time > 0
        
        # 7. 验证结果包含预期的统计信息
        assert result.rms_error is not None, "结果应包含RMS误差"
        assert result.pv_error is not None, "结果应包含PV误差"
        assert result.strehl_ratio is not None, "结果应包含Strehl比"
        
        # 验证高斯光束的特性
        # 对于理想高斯光束，Strehl比应该接近1.0
        assert result.strehl_ratio > 0.8, f"高斯光束Strehl比应该>0.8，实际为{result.strehl_ratio}"
        
        print(f"✅ 计算结果验证通过:")
        print(f"   RMS误差: {result.rms_error:.6f}")
        print(f"   PV误差: {result.pv_error:.6f}")
        print(f"   Strehl比: {result.strehl_ratio:.6f}")
        print(f"   计算时间: {result.computation_time:.3f}秒")
        
        return task, result
    
    def test_gaussian_with_aberrations_workflow(self):
        """测试带像差的高斯Fresnel衍射工作流"""
        # 创建带像差的高斯波前任务
        task = self.create_gaussian_wavefront_task("带像差")
        
        # 添加像差参数（离焦、像散、三叶像差）
        task.parameters["zernike_coefficients"] = [
            0.1,    # 离焦（轻微影响高斯分布）
            -0.05,   # 像散
            0.02     # 三叶像差
        ]
        
        # 更新任务参数
        updated_task = self.task_service.update_task(
            task.id,
            parameters=task.parameters
        )
        assert updated_task.parameters["zernike_coefficients"] == [
            0.1, -0.05, 0.02
        ]
        
        # 启动任务
        self.task_service.start_task(updated_task.id)
        
        # 提交计算
        computation_id = self.computation_service.submit_computation(
            updated_task.id,
            updated_task.parameters,
            "wavefront"
        )
        
        # 等待计算完成
        max_wait_time = 60
        start_time = time.time()
        computation_completed = False
        
        while (time.time() - start_time) < max_wait_time and not computation_completed:
            status_info = self.computation_service.get_computation_status(computation_id)
            status = status_info.get("status", "unknown")
            
            if status == "completed":
                computation_completed = True
                break
            elif status == "failed":
                pytest.fail(f"带像差计算失败: {status_info}")
                break
            time.sleep(0.5)
        
        assert computation_completed, "带像差计算未在预期时间内完成"
        
        # 获取结果
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None
        
        # 验证像差对结果的影响
        # 有像差的光束Strehl比应该比理想高斯低
        assert result.strehl_ratio < 0.8, f"带像差光束Strehl比应该<0.8，实际为{result.strehl_ratio}"
        
        print(f"✅ 带像差计算结果验证通过:")
        print(f"   RMS误差: {result.rms_error:.6f}")
        print(f"   PV误差: {result.pv_error:.6f}")
        print(f"   Strehl比: {result.strehl_ratio:.6f}（应该比理想高斯低）")
        
        return updated_task, result
    
    def test_multiple_gaussian_tasks_concurrent(self):
        """测试多个高斯波前任务的并发处理"""
        tasks = []
        computation_ids = []
        
        # 创建3个不同参数的高斯任务
        parameter_sets = [
            {"wavelength": 632.8, "aperture_diameter": 10.0, "grid_size": 32},
            {"wavelength": 532.0, "aperture_diameter": 8.0, "grid_size": 32},
            {"wavelength": 488.0, "aperture_diameter": 12.0, "grid_size": 32}
        ]
        
        for i, params in enumerate(parameter_sets):
            task = self.create_gaussian_wavefront_task(f"并发任务{i+1}")
            task.parameters.update(params)
            
            updated_task = self.task_service.update_task(task.id, parameters=task.parameters)
            self.task_service.start_task(updated_task.id)
            
            computation_id = self.computation_service.submit_computation(
                updated_task.id,
                updated_task.parameters,
                "wavefront"
            )
            
            tasks.append(updated_task)
            computation_ids.append(computation_id)
        
        print(f"✅ 创建了{len(tasks)}个并发任务")
        
        # 等待所有计算完成
        max_wait_time = 120
        start_time = time.time()
        completed_count = 0
        
        while (time.time() - start_time) < max_wait_time and completed_count < len(tasks):
            completed_count = 0
            
            for computation_id in computation_ids:
                status_info = self.computation_service.get_computation_status(computation_id)
                if status_info.get("status") == "completed":
                    completed_count += 1
            
            if completed_count < len(tasks):
                print(f"⏳ 并发计算进度: {completed_count}/{len(tasks)}")
                time.sleep(2)
            else:
                break
        
        assert completed_count == len(tasks), f"只有{completed_count}/{len(tasks)}个任务完成"
        
        # 验证所有结果
        all_results = []
        for computation_id in computation_ids:
            result = self.computation_service.get_computation_result(computation_id)
            assert result is not None
            all_results.append(result)
        
        # 验证不同波长产生不同的结果
        strehl_ratios = [r.strehl_ratio for r in all_results if r.strehl_ratio]
        assert len(set(streh_ratios)) > 1, "不同波长应该产生不同的Strehl比"
        
        print(f"✅ 并发计算验证通过:")
        for i, result in enumerate(all_results):
            print(f"   任务{i+1}: Strehl={result.strehl_ratio:.3f}, RMS={result.rms_error:.6f}")
        
        return tasks, all_results
    
    def test_task_status_tracking(self):
        """测试任务状态跟踪功能"""
        task = self.create_gaussian_wavefront_task("状态跟踪")
        
        # 初始状态检查
        assert task.status == Status.PENDING
        
        # 启动任务
        started_task = self.task_service.start_task(task.id)
        assert started_task.status == Status.IN_PROGRESS
        
        # 检查服务级别的状态查询
        status_tasks = self.task_service.get_tasks_by_status(Status.IN_PROGRESS)
        assert any(t.id == task.id for t in status_tasks)
        
        # 提交计算并跟踪状态
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        # 跟踪计算状态变化
        status_history = []
        max_wait_time = 30
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status_info = self.computation_service.get_computation_status(computation_id)
            current_status = status_info.get("status")
            
            if current_status not in status_history:
                status_history.append(current_status)
                print(f"状态变更: {current_status}")
            
            if current_status == "completed":
                break
            elif current_status == "failed":
                pytest.fail("计算在状态跟踪中失败")
                break
            
            time.sleep(0.5)
        
        # 验证状态历史
        assert "running" in status_history, "应该有运行状态"
        assert "completed" in status_history, "应该有完成状态"
        
        print(f"✅ 状态跟踪验证通过，状态历史: {status_history}")
        
        return task, computation_id, status_history
    
    def test_result_persistence_and_retrieval(self):
        """测试结果持久化和检索"""
        task = self.create_gaussian_wavefront_task("持久化测试")
        self.task_service.start_task(task.id)
        
        # 提交计算
        computation_id = self.computation_service.submit_computation(
            task.id,
            task.parameters,
            "wavefront"
        )
        
        # 等待计算完成
        max_wait_time = 60
        start_time = time.time()
        
        while (time.time() - start_time) < max_wait_time:
            status_info = self.computation_service.get_computation_status(computation_id)
            if status_info.get("status") == "completed":
                break
            time.sleep(1)
        
        # 完成任务
        self.task_service.complete_task(task.id, computation_time=time.time() - start_time)
        
        # 获取计算结果
        result = self.computation_service.get_computation_result(computation_id)
        assert result is not None
        
        # 验证结果持久化 - 通过仓储直接查询
        db_results = self.result_repo.find_by_task_id(task.id)
        assert len(db_results) >= 1, "数据库中应该有计算结果"
        
        # 查找刚刚创建的结果
        persisted_result = None
        for db_result in db_results:
            if db_result.created_at >= result.created_at:
                persisted_result = db_result
                break
        
        assert persisted_result is not None, "应该找到持久化的结果"
        assert persisted_result.id == result.id
        assert persisted_result.task_id == task.id
        assert persisted_result.rms_error == result.rms_error
        assert persisted_result.strehl_ratio == result.strehl_ratio
        
        print(f"✅ 结果持久化验证通过:")
        print(f"   数据库结果数: {len(db_results)}")
        print(f"   持久化结果ID: {persisted_result.id}")
        print(f"   服务结果ID: {result.id}")
        print(f"   RMS误差匹配: {persisted_result.rms_error == result.rms_error}")
        
        return task, result, persisted_result


if __name__ == "__main__":
    # 可以直接运行此测试文件进行调试
    test_suite = TestGaussianWavefrontFresnelEndToEnd()
    test_suite.setup_method()
    
    try:
        test_suite.test_gaussian_fresnel_complete_workflow()
        print("🎉 高斯Fresnel衍射完整工作流测试通过！")
    finally:
        test_suite.teardown_method()