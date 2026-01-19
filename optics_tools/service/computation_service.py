"""
计算服务
"""

from typing import Optional, Callable, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime
import threading
import time

from ..domain.entities.task import Task
from ..domain.entities.computation_result import ComputationResult
from ..domain.entities.result_type import ResultType
from ..domain.exceptions.computation_exceptions import (
    ComputationFailedError,
    ComputationNotFoundError,
    ComputationValidationError,
)
from ..domain.repositories.result_repository import (
    ResultRepository,
    ComputationResultFilter,
)
from ..domain.repositories.task_repository import TaskRepository
from ..domain.events.computation_events import (
    ComputationStartedEvent,
    ComputationCompletedEvent,
    ComputationFailedEvent,
    ComputationProgressEvent,
    ComputationCancelledEvent,
)
from ..domain.events.event_bus import publish_event
from ..computation.engines.base_engine import ComputationEngine
from ..computation.engine_registry import EngineRegistry


class ComputationService:
    """计算服务"""

    def __init__(
        self,
        task_repository: TaskRepository,
        result_repository: ResultRepository,
        engine_registry: EngineRegistry,
    ):
        self.task_repository = task_repository
        self.result_repository = result_repository
        self.engine_registry = engine_registry
        self._running_computations: Dict[UUID, threading.Thread] = {}
        self._computation_cancelled: Dict[UUID, bool] = {}

    def submit_computation(
        self, task_id: UUID, progress_callback: Optional[Callable] = None
    ) -> bool:
        """提交计算任务"""
        task = self.task_repository.find_by_id(task_id)
        if not task:
            raise ComputationNotFoundError(str(task_id))

        if not task.task_type.is_computational():
            raise ComputationValidationError(
                "task_type", task.task_type.value, f"Task type {task.task_type.value} is not computational"
            )

        if task_id in self._running_computations:
            return False  # 已在计算中

        # 获取计算引擎
        engine = self.engine_registry.get_engine(task.task_type)
        if not engine:
            raise ComputationFailedError(
                f"No engine found for task type {task.task_type.value}"
            )

        # 验证参数
        if not engine.validate_parameters(task.parameters):
            raise ComputationValidationError("parameters", str(task.parameters), "Invalid computation parameters")

        # 异步执行计算
        thread = threading.Thread(
            target=self._execute_computation, args=(task, engine, progress_callback)
        )
        self._running_computations[task_id] = thread
        self._computation_cancelled[task_id] = False

        thread.start()
        return True

    def get_computation_result(self, task_id: UUID) -> Optional[ComputationResult]:
        """获取计算结果"""
        results = self.result_repository.find_by_task_id(task_id)
        return results[-1] if results else None

    def cancel_computation(self, task_id: UUID) -> bool:
        """取消计算"""
        if task_id in self._running_computations:
            self._computation_cancelled[task_id] = True

            # 发布取消事件
            event = ComputationCancelledEvent(task_id, "User cancelled")
            publish_event(event)

            return True
        return False

    def is_computation_running(self, task_id: UUID) -> bool:
        """检查计算是否正在运行"""
        if task_id not in self._running_computations:
            return False

        thread = self._running_computations[task_id]
        return thread.is_alive()

    def get_computation_status(self, task_id: UUID) -> Dict[str, Any]:
        """获取计算状态"""
        if task_id in self._running_computations:
            thread = self._running_computations[task_id]
            return {
                "status": "running",
                "is_alive": thread.is_alive(),
                "cancelled": self._computation_cancelled.get(task_id, False),
            }

        # 检查是否有结果
        result = self.get_computation_result(task_id)
        if result:
            return {
                "status": "completed",
                "result_id": str(result.id),
                "computation_time": result.computation_time,
            }

        return {"status": "not_found"}

    def cleanup_completed_threads(self) -> int:
        """清理已完成的线程"""
        completed_count = 0

        for task_id in list(self._running_computations.keys()):
            thread = self._running_computations[task_id]

            if not thread.is_alive():
                del self._running_computations[task_id]
                if task_id in self._computation_cancelled:
                    del self._computation_cancelled[task_id]
                completed_count += 1

        return completed_count

    def get_results(
        self,
        filters: Optional[ComputationResultFilter] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[ComputationResult], int]:
        """获取计算结果列表"""
        if filters is None:
            filters = ComputationResultFilter()

        return self.result_repository.find_paginated(filters, skip, limit)

    def delete_result(self, result_id: UUID) -> bool:
        """删除计算结果"""
        return self.result_repository.delete(result_id)

    def get_computation_statistics(self) -> Dict[str, Any]:
        """获取计算统计信息"""
        # 按结果类型统计
        type_stats = {}
        for result_type in ResultType:
            results = self.result_repository.find_by_type(result_type.value)
            type_stats[result_type.value] = len(results)

        # 计算性能统计
        all_results = self.result_repository.find_all()
        completed_results = [r for r in all_results if r.computation_time is not None]

        if completed_results:
            avg_time = sum(r.computation_time for r in completed_results) / len(
                completed_results
            )
            min_time = min(r.computation_time for r in completed_results)
            max_time = max(r.computation_time for r in completed_results)
        else:
            avg_time = min_time = max_time = 0

        return {
            "by_type": type_stats,
            "total_results": len(all_results),
            "completed_results": len(completed_results),
            "average_computation_time": round(avg_time, 2),
            "min_computation_time": round(min_time, 2),
            "max_computation_time": round(max_time, 2),
            "running_computations": len(self._running_computations),
        }

    def _execute_computation(
        self,
        task: Task,
        engine: ComputationEngine,
        progress_callback: Optional[Callable] = None,
    ) -> None:
        """执行计算"""
        task_id = task.id

        try:
            # 发布开始事件
            start_event = ComputationStartedEvent(task_id, task.task_type.value)
            publish_event(start_event)

            # 更新任务状态为进行中
            task.start()
            self.task_repository.update(task)

            # 创建进度回调包装器
            def progress_wrapper(progress: float, message: Optional[str] = None):
                if self._computation_cancelled.get(task_id, False):
                    raise ComputationFailedError("Computation cancelled")

                # 发布进度事件
                progress_event = ComputationProgressEvent(task_id, progress, message)
                publish_event(progress_event)

                # 调用外部回调
                if progress_callback:
                    progress_callback(progress, message)

            # 执行计算
            start_time = time.time()
            result = engine.compute(task.parameters, progress_wrapper)
            computation_time = time.time() - start_time

            # 保存结果
            saved_result = self._save_computation_result(
                task_id, result, computation_time
            )

            # 更新任务状态为完成
            task.complete()
            task.set_computation_time(computation_time)
            self.task_repository.update(task)

            # 发布完成事件
            complete_event = ComputationCompletedEvent(task_id, saved_result)
            publish_event(complete_event)

        except Exception as e:
            # 计算失败
            error_message = str(e)

            # 更新任务状态为失败
            task.fail(error_message)
            self.task_repository.update(task)

            # 发布失败事件
            fail_event = ComputationFailedEvent(
                task_id, error_message, task.task_type.value
            )
            publish_event(fail_event)

        finally:
            # 清理线程记录
            if task_id in self._running_computations:
                del self._running_computations[task_id]
            if task_id in self._computation_cancelled:
                del self._computation_cancelled[task_id]

    def _save_computation_result(
        self, task_id: UUID, result: "ComputationResult", computation_time: float
    ) -> ComputationResult:
        """保存计算结果"""
        # 创建领域实体
        domain_result = ComputationResult(
            id=uuid4(),
            task_id=task_id,
            result_type=ResultType.STATISTICS,  # 根据实际结果类型设置
            computation_time=computation_time,
            rms_error=getattr(result, "rms_error", None),
            pv_error=getattr(result, "pv_error", None),
            strehl_ratio=getattr(result, "strehl_ratio", None),
            wavefront_plot=getattr(result, "wavefront_plot", None),
            intensity_plot=getattr(result, "intensity_plot", None),
            phase_plot=getattr(result, "phase_plot", None),
            psf_plot=getattr(result, "psf_plot", None),
        )

        # 保存到数据库
        return self.result_repository.create(domain_result)
