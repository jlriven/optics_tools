"""
任务仓储实现
"""
from typing import List, Optional, Union
from uuid import UUID
from datetime import datetime
from contextlib import contextmanager
from sqlmodel import Session, select, and_, or_, func, desc

from ...domain.entities.task import Task
from ...domain.entities.priority import Priority
from ...domain.entities.status import Status
from ...domain.entities.task_type import TaskType
from ...domain.repositories.task_repository import TaskRepository, TaskFilter
from ...infrastructure.database.models import TaskTable
from ...infrastructure.database.connection import DatabaseManager


class TaskRepositoryImpl(TaskRepository):
    """任务仓储实现"""
    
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
            session = self.db_manager.get_session()
            return session
        else:
            raise ValueError("No session or database manager available")
    
    @contextmanager
    def _managed_session(self):
        """上下文管理器，确保session正确关闭"""
        if self.session:
            yield self.session
        elif self.db_manager:
            session = self.db_manager.get_session()
            try:
                yield session
            finally:
                session.close()
        else:
            raise ValueError("No session or database manager available")
    
    def create(self, task: Task) -> Task:
        """创建任务"""
        with self._managed_session() as session:
            db_task = TaskTable(
                id=task.id,
                title=task.title,
                description=task.description,
                task_type=task.task_type.value,  # 使用枚举值
                priority=task.priority.value,    # 使用枚举值
                status=task.status.value,      # 使用枚举值
                created_at=task.created_at,
                updated_at=task.updated_at,
                started_at=task.started_at,
                completed_at=task.completed_at,
                due_date=task.due_date,
                computation_time=task.computation_time,
                error_message=task.error_message
            )
            
            db_task.set_tags_list(task.tags)
            db_task.set_parameters_dict(task.parameters)
            db_task.set_results_dict(task.results)
            db_task.set_metadata_dict(task.metadata)
            
            session.add(db_task)
            session.commit()
            session.refresh(db_task)
            
            return self._map_to_entity(db_task)
    
    def find_by_id(self, task_id: UUID) -> Optional[Task]:
        """根据ID查找任务"""
        with self._managed_session() as session:
            statement = select(TaskTable).where(TaskTable.id == task_id)
            result = session.execute(statement).first()
            db_task = result[0] if result else None
            return self._map_to_entity(db_task) if db_task else None
    
    def find_all(self, filters: Optional[TaskFilter] = None) -> List[Task]:
        """查找所有任务"""
        with self._managed_session() as session:
            statement = select(TaskTable)
            
            if filters:
                statement = self._apply_filters(statement, filters)
            
            db_tasks = session.execute(statement).all()
            return [self._map_to_entity(task[0]) for task in db_tasks]
    
    def find_paginated(self, filters: Optional[TaskFilter] = None,
                      skip: int = 0, limit: int = 100) -> tuple[List[Task], int]:
        """分页查找任务"""
        with self._managed_session() as session:
            count_statement = select(func.count(TaskTable.id))

            if filters:
                statement = self._apply_filters(select(TaskTable), filters)
                count_statement = self._apply_filters(count_statement, filters)
            else:
                statement = select(TaskTable)

            if filters and filters.order_by:
                order_column = getattr(TaskTable, filters.order_by, TaskTable.created_at)
                if filters.order_desc:
                    statement = statement.order_by(desc(order_column))
                else:
                    statement = statement.order_by(order_column)

            total = session.execute(count_statement).scalar()

            statement = statement.offset(skip).limit(limit)
            db_tasks = session.execute(statement).all()

            tasks = [self._map_to_entity(task[0]) for task in db_tasks]
            return tasks, total
    
    def update(self, task: Task) -> Task:
        """更新任务"""
        with self._managed_session() as session:
            statement = select(TaskTable).where(TaskTable.id == task.id)
            result = session.execute(statement).first()
            db_task = result[0] if result else None
            
            if db_task:
                # 更新基本字段
                db_task.title = task.title
                db_task.description = task.description
                db_task.task_type = task.task_type
                db_task.priority = task.priority
                db_task.status = task.status
                db_task.updated_at = task.updated_at
                db_task.started_at = task.started_at
                db_task.completed_at = task.completed_at
                db_task.due_date = task.due_date
                db_task.computation_time = task.computation_time
                db_task.error_message = task.error_message
                
                # 更新JSON字段
                db_task.set_tags_list(task.tags)
                db_task.set_parameters_dict(task.parameters)
                db_task.set_results_dict(task.results)
                db_task.set_metadata_dict(task.metadata)
                
                session.commit()
                session.refresh(db_task)
                
                return self._map_to_entity(db_task)
            
            raise ValueError(f"Task with ID {task.id} not found")
    
    def delete(self, task_id: UUID) -> bool:
        """删除任务"""
        with self._managed_session() as session:
            statement = select(TaskTable).where(TaskTable.id == task_id)
            result = session.execute(statement).first()
            db_task = result[0] if result else None
            
            if db_task:
                session.delete(db_task)
                session.commit()
                return True
            
            return False
    
    def count(self, filters: Optional[TaskFilter] = None) -> int:
        """统计任务数量"""
        with self._managed_session() as session:
            statement = select(func.count(TaskTable.id))
            
            if filters:
                statement = self._apply_filters(statement, filters)
            
            return session.execute(statement).scalar()
    
    def find_by_status(self, status: str) -> List[Task]:
        """根据状态查找任务"""
        with self._managed_session() as session:
            statement = select(TaskTable).where(TaskTable.status == status)
            db_tasks = session.execute(statement).all()
            return [self._map_to_entity(task[0]) for task in db_tasks]
    
    def find_by_type(self, task_type: str) -> List[Task]:
        """根据类型查找任务"""
        with self._managed_session() as session:
            statement = select(TaskTable).where(TaskTable.task_type == task_type)
            db_tasks = session.execute(statement).all()
            return [self._map_to_entity(task[0]) for task in db_tasks]

    def find_by_priority(self, priority: str) -> List[Task]:
        """根据优先级查找任务"""
        with self._managed_session() as session:
            statement = select(TaskTable).where(TaskTable.priority == priority)
            db_tasks = session.execute(statement).all()
            return [self._map_to_entity(task[0]) for task in db_tasks]
    
    def find_by_tags(self, tags: List[str]) -> List[Task]:
        """根据标签查找任务"""
        with self._managed_session() as session:
            # Get all tasks and filter tags in Python to avoid SQL encoding issues
            all_tasks = session.execute(select(TaskTable)).all()
            filtered_tasks = []
            
            for task_row in all_tasks:
                task = self._map_to_entity(task_row[0])
                # Check if any of the requested tags match the task's tags
                for tag in tags:
                    if any(tag in task_tag for task_tag in task.tags):
                        filtered_tasks.append(task)
                        break
            
            return filtered_tasks
    
    def search(self, query: str) -> List[Task]:
        """搜索任务"""
        with self._managed_session() as session:
            # Get all tasks and filter in Python to avoid SQL encoding issues
            all_tasks = session.execute(select(TaskTable)).all()
            filtered_tasks = []
            
            for task_row in all_tasks:
                task = self._map_to_entity(task_row[0])
                # Check if query matches title or description (handle None values)
                title = task.title or ""
                description = task.description or ""
                if query in title or query in description:
                    filtered_tasks.append(task)
            
            return filtered_tasks
    
    def _apply_filters(self, statement, filters: TaskFilter):
        """应用过滤条件"""
        if filters.status and filters.status is not None:
            # Handle both string and enum values
            status_value = filters.status.value if hasattr(filters.status, 'value') else filters.status
            statement = statement.where(TaskTable.status == status_value)
        
        if filters.priority and filters.priority is not None:
            # Handle both string and enum values
            priority_value = filters.priority.value if hasattr(filters.priority, 'value') else filters.priority
            statement = statement.where(TaskTable.priority == priority_value)
        
        if filters.task_type and filters.task_type is not None:
            # Handle both string and enum values
            task_type_value = filters.task_type.value if hasattr(filters.task_type, 'value') else filters.task_type
            statement = statement.where(TaskTable.task_type == task_type_value)
        
        search_query = getattr(filters, 'search_query', None) or getattr(filters, 'search', None)
        if search_query:
            search_pattern = f"%{search_query}%"
            statement = statement.where(
                or_(
                    TaskTable.title.like(search_pattern),
                    TaskTable.description.like(search_pattern)
                )
            )
        
        if filters.has_parameters is True:
            statement = statement.where(TaskTable.parameters.isnot(None))
        elif filters.has_parameters is False:
            statement = statement.where(TaskTable.parameters.is_(None))
        
        if filters.has_results is True:
            statement = statement.where(TaskTable.results.isnot(None))
        elif filters.has_results is False:
            statement = statement.where(TaskTable.results.is_(None))
        
        if filters.computation_time_min is not None:
            statement = statement.where(TaskTable.computation_time >= filters.computation_time_min)
        
        if filters.computation_time_max is not None:
            statement = statement.where(TaskTable.computation_time <= filters.computation_time_max)
        
        # 时间过滤
        if filters.created_after:
            statement = statement.where(TaskTable.created_at >= filters.created_after)
        
        if filters.created_before:
            statement = statement.where(TaskTable.created_at <= filters.created_before)
        
        if filters.updated_after:
            statement = statement.where(TaskTable.updated_at >= filters.updated_after)
        
        if filters.updated_before:
            statement = statement.where(TaskTable.updated_at <= filters.updated_before)
        
        # 完成时间过滤（根据状态和更新时间推断）
        if filters.completed_after:
            statement = statement.where(
                and_(
                    TaskTable.status == Status.COMPLETED,
                    TaskTable.updated_at >= filters.completed_after
                )
            )
        
        if filters.completed_before:
            statement = statement.where(
                and_(
                    TaskTable.status == Status.COMPLETED,
                    TaskTable.updated_at <= filters.completed_before
                )
            )
        
        return statement
    
    def _map_to_entity(self, db_task: TaskTable) -> Task:
        """将数据库模型映射为领域实体"""
        return Task(
            id=db_task.id,
            title=db_task.title,
            description=db_task.description,
            task_type=TaskType(db_task.task_type),
            priority=Priority(db_task.priority),
            status=Status(db_task.status),
            created_at=db_task.created_at,
            updated_at=db_task.updated_at,
            started_at=db_task.started_at,
            completed_at=db_task.completed_at,
            due_date=db_task.due_date,
            tags=db_task.get_tags_list(),
            parameters=db_task.get_parameters_dict(),
            results=db_task.get_results_dict(),
            computation_time=db_task.computation_time,
            error_message=db_task.error_message,
            metadata=db_task.get_metadata_dict()
        )
