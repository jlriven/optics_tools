"""
计算结果仓储实现
"""

from typing import List, Optional, Union
from uuid import UUID
from sqlmodel import Session, select, and_, or_, func, desc

from ...domain.entities.computation_result import ComputationResult
from ...domain.entities.result_type import ResultType
from ...domain.repositories.result_repository import (
    ResultRepository,
    ComputationResultFilter,
)
from ...infrastructure.database.models import ComputationResultTable
from ...infrastructure.database.connection import DatabaseManager


class ResultRepositoryImpl(ResultRepository):
    """计算结果仓储实现"""

    def __init__(self, session_or_manager: Union[Session, DatabaseManager]):
        if isinstance(session_or_manager, DatabaseManager):
            self.db_manager = session_or_manager
            self.session = None
        else:
            self.db_manager = None
            self.session = session_or_manager
    
    def _get_session(self) -> Session:
        if self.session:
            return self.session
        elif self.db_manager:
            return self.db_manager.get_session()
        else:
            raise ValueError("No session or database manager available")

    def create(self, result: ComputationResult) -> ComputationResult:
        """保存计算结果"""
        session = self._get_session()
        db_result = ComputationResultTable(
            id=result.id,
            task_id=result.task_id,
            result_type=result.result_type.value,  # 使用枚举值
            data_path=result.data_path,
            created_at=result.created_at,
            computation_time=result.computation_time,
            rms_error=result.rms_error,
            pv_error=result.pv_error,
            strehl_ratio=result.strehl_ratio,
            wavefront_plot=result.wavefront_plot,
            intensity_plot=result.intensity_plot,
            phase_plot=result.phase_plot,
            psf_plot=result.psf_plot,
        )

        # 设置JSON字段
        db_result.set_metadata_dict(result.metadata)
        db_result.set_wavefront_data_list(result.wavefront_data or [])
        db_result.set_intensity_data_list(result.intensity_data or [])
        db_result.set_phase_data_list(result.phase_data or [])

        session.add(db_result)
        session.commit()
        session.refresh(db_result)

        return self._map_to_entity(db_result)

    def save(self, result: ComputationResult) -> ComputationResult:
        """保存计算结果（别名方法）"""
        return self.create(result)

    def find_by_id(self, result_id: UUID) -> Optional[ComputationResult]:
        """根据ID查找结果"""
        session = self._get_session()
        statement = select(ComputationResultTable).where(
            ComputationResultTable.id == result_id
        )
        db_result = session.execute(statement).first()
        return self._map_to_entity(db_result) if db_result else None

    def find_by_task_id(self, task_id: UUID) -> List[ComputationResult]:
        """根据任务ID查找结果"""
        statement = select(ComputationResultTable).where(
            ComputationResultTable.task_id == task_id
        )
        db_results = self._get_session().execute(statement).all()
        return [self._map_to_entity(result) for result in db_results]

    def find_all(
        self, filters: Optional[ComputationResultFilter] = None
    ) -> List[ComputationResult]:
        """查找所有结果"""
        statement = select(ComputationResultTable)

        if filters:
            statement = self._apply_filters(statement, filters)

        db_results = self._get_session().execute(statement).all()
        return [self._map_to_entity(result) for result in db_results]

    def find_paginated(
        self,
        filters: Optional[ComputationResultFilter] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[List[ComputationResult], int]:
        """分页查找结果"""
        # 构建查询
        statement = select(ComputationResultTable)
        count_statement = select(func.count(ComputationResultTable.id))

        if filters:
            statement = self._apply_filters(statement, filters)
            count_statement = self._apply_filters(count_statement, filters)

        # 应用排序
        if filters:
            order_column = getattr(
                ComputationResultTable,
                filters.order_by,
                ComputationResultTable.created_at,
            )
            if filters.order_desc:
                statement = statement.order_by(desc(order_column))
            else:
                statement = statement.order_by(order_column)

        # 获取总数
        total = self._get_session().exec(count_statement).one()

        # 应用分页
        statement = statement.offset(skip).limit(limit)
        db_results = self._get_session().execute(statement).all()

        results = [self._map_to_entity(result) for result in db_results]
        return results, total

    def update(self, result: ComputationResult) -> ComputationResult:
        """更新结果"""
        statement = select(ComputationResultTable).where(
            ComputationResultTable.id == result.id
        )
        db_result = self._get_session().exec(statement).first()

        if db_result:
            # 更新基本字段
            db_result.data_path = result.data_path
            db_result.computation_time = result.computation_time
            db_result.rms_error = result.rms_error
            db_result.pv_error = result.pv_error
            db_result.strehl_ratio = result.strehl_ratio
            db_result.wavefront_plot = result.wavefront_plot
            db_result.intensity_plot = result.intensity_plot
            db_result.phase_plot = result.phase_plot
            db_result.psf_plot = result.psf_plot

            # 更新JSON字段
            db_result.set_metadata_dict(result.metadata)
            db_result.set_wavefront_data_list(result.wavefront_data or [])
            db_result.set_intensity_data_list(result.intensity_data or [])
            db_result.set_phase_data_list(result.phase_data or [])

            self._get_session().commit()
            self._get_session().refresh(db_result)

            return self._map_to_entity(db_result)

        raise ValueError(f"Computation result with ID {result.id} not found")

    def delete(self, result_id: UUID) -> bool:
        """删除结果"""
        statement = select(ComputationResultTable).where(
            ComputationResultTable.id == result_id
        )
        db_result = self._get_session().exec(statement).first()

        if db_result:
            self._get_session().delete(db_result)
            self._get_session().commit()
            return True

        return False

    def delete_by_task_id(self, task_id: UUID) -> bool:
        """根据任务ID删除结果"""
        statement = select(ComputationResultTable).where(
            ComputationResultTable.task_id == task_id
        )
        db_results = self._get_session().execute(statement).all()

        for db_result in db_results:
            self._get_session().delete(db_result)

        self._get_session().commit()
        return len(db_results) > 0

    def count(self, filters: Optional[ComputationResultFilter] = None) -> int:
        """统计结果数量"""
        statement = select(func.count(ComputationResultTable.id))

        if filters:
            statement = self._apply_filters(statement, filters)

        return self._get_session().execute(statement).one()

    def find_by_type(self, result_type: str) -> List[ComputationResult]:
        """根据结果类型查找"""
        statement = select(ComputationResultTable).where(
            ComputationResultTable.result_type == ResultType(result_type)
        )
        db_results = self._get_session().execute(statement).all()
        return [self._map_to_entity(result) for result in db_results]

    def _apply_filters(self, statement, filters: ComputationResultFilter):
        """应用过滤条件"""
        if filters.task_id:
            statement = statement.where(
                ComputationResultTable.task_id == filters.task_id
            )

        if filters.result_type:
            statement = statement.where(
                ComputationResultTable.result_type == filters.result_type
            )

        if filters.created_after:
            statement = statement.where(
                ComputationResultTable.created_at >= filters.created_after
            )

        if filters.created_before:
            statement = statement.where(
                ComputationResultTable.created_at <= filters.created_before
            )

        if filters.computation_time_min:
            statement = statement.where(
                ComputationResultTable.computation_time >= filters.computation_time_min
            )

        if filters.computation_time_max:
            statement = statement.where(
                ComputationResultTable.computation_time <= filters.computation_time_max
            )

        if filters.rms_error_min:
            statement = statement.where(
                ComputationResultTable.rms_error >= filters.rms_error_min
            )

        if filters.rms_error_max:
            statement = statement.where(
                ComputationResultTable.rms_error <= filters.rms_error_max
            )

        return statement

    def _map_to_entity(self, db_result: ComputationResultTable) -> ComputationResult:
        """将数据库模型映射为领域实体"""
        return ComputationResult(
            id=db_result.id,
            task_id=db_result.task_id,
            result_type=ResultType(db_result.result_type) if isinstance(db_result.result_type, str) else ResultType(db_result.result_type.value),
            data_path=db_result.data_path,
            metadata=db_result.get_metadata_dict(),
            created_at=db_result.created_at,
            computation_time=db_result.computation_time,
            rms_error=db_result.rms_error,
            pv_error=db_result.pv_error,
            strehl_ratio=db_result.strehl_ratio,
            wavefront_plot=db_result.wavefront_plot,
            intensity_plot=db_result.intensity_plot,
            phase_plot=db_result.phase_plot,
            psf_plot=db_result.psf_plot,
            wavefront_data=db_result.get_wavefront_data_list(),
            intensity_data=db_result.get_intensity_data_list(),
            phase_data=db_result.get_phase_data_list(),
        )
