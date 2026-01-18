"""
任务仓储实现
"""
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from sqlmodel import Session, select, and_, or_, func, desc

from ...domain.entities.task import Task
from ...domain.entities.priority import Priority
from ...domain.entities.status import Status
from ...domain.entities.task_type import TaskType
from ...domain.repositories.task_repository import TaskRepository, TaskFilter
from ...infrastructure.database.models import TaskTable


class TaskRepositoryImpl(TaskRepository):
    """任务仓储实现"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create(self, task: Task) -> Task:
        """创建任务"""
        db_task = TaskTable(
            id=task.id,
            title=task.title,
            description=task.description,
            task_type=task.task_type,
            priority=task.priority,
            status=task.status,
            created_at=task.created_at,
            updated_at=task.updated_at,
            due_date=task.due_date,
            computation_time=task.computation_time,
            error_message=task.error_message
        )
        
        # 设置JSON字段
        db_task.set_tags_list(task.tags)
        db_task.set_parameters_dict(task.parameters)
        db_task.set_results_dict(task.results)
        db_task.set_metadata_dict(task.metadata)
        
        self.session.add(db_task)
        self.session.commit()
        self.session.refresh(db_task)
        
        return self._map_to_entity(db_task)
    
    def find_by_id(self, task_id: UUID) -> Optional[Task]:
        """根据ID查找任务"""
        statement = select(TaskTable).where(TaskTable.id == task_id)
        db_task = self.session.exec(statement).first()
        return self._map_to_entity(db_task) if db_task else None
    
    def find_all(self, filters: Optional[TaskFilter] = None) -> List[Task]:
        """查找所有任务"""
        statement = select(TaskTable)
        
        if filters:
            statement = self._apply_filters(statement, filters)
        
        db_tasks = self.session.exec(statement).all()
        return [self._map_to_entity(task) for task in db_tasks]
    
    def find_paginated(self, filters: Optional[TaskFilter] = None,
                      skip: int = 0, limit: int = 100) -> tuple[List[Task], int]:
        """分页查找任务"""
        # 构建查询
        statement = select(TaskTable)
        count_statement = select(func.count(TaskTable.id))
        
        if filters:
            statement = self._apply_filters(statement, filters)
            count_statement = self._apply_filters(count_statement, filters)
        
        # 应用排序
        if filters:
            order_column = getattr(TaskTable, filters.order_by, TaskTable.created_at)
            if filters.order_desc:
                statement = statement.order_by(desc(order_column))
            else:
                statement = statement.order_by(order_column)
        
        # 获取总数
        total = self.session.exec(count_statement).one()
        
        # 应用分页
        statement = statement.offset(skip).limit(limit)
        db_tasks = self.session.exec(statement).all()
        
        tasks = [self._map_to_entity(task) for task in db_tasks]
        return tasks, total
    
    def update(self, task: Task) -> Task:
        """更新任务"""
        statement = select(TaskTable).where(TaskTable.id == task.id)
        db_task = self.session.exec(statement).first()
        
        if db_task:
            # 更新基本字段
            db_task.title = task.title
            db_task.description = task.description
            db_task.task_type = task.task_type
            db_task.priority = task.priority
            db_task.status = task.status
            db_task.updated_at = task.updated_at
            db_task.due_date = task.due_date
            db_task.computation_time = task.computation_time
            db_task.error_message = task.error_message
            
            # 更新JSON字段
            db_task.set_tags_list(task.tags)
            db_task.set_parameters_dict(task.parameters)
            db_task.set_results_dict(task.results)
            db_task.set_metadata_dict(task.metadata)
            
            self.session.commit()
            self.session.refresh(db_task)
            
            return self._map_to_entity(db_task)
        
        raise ValueError(f"Task with ID {task.id} not found")
    
    def delete(self, task_id: UUID) -> bool:
        """删除任务"""
        statement = select(TaskTable).where(TaskTable.id == task_id)
        db_task = self.session.exec(statement).first()
        
        if db_task:
            self.session.delete(db_task)
            self.session.commit()
            return True
        
        return False
    
    def count(self, filters: Optional[TaskFilter] = None) -> int:
        """统计任务数量"""
        statement = select(func.count(TaskTable.id))
        
        if filters:
            statement = self._apply_filters(statement, filters)
        
        return self.session.exec(statement).one()
    
    def find_by_status(self, status: str) -> List[Task]:
        """根据状态查找任务"""
        statement = select(TaskTable).where(TaskTable.status == Status(status))
        db_tasks = self.session.exec(statement).all()
        return [self._map_to_entity(task) for task in db_tasks]
    
    def find_by_type(self, task_type: str) -> List[Task]:
        """根据类型查找任务"""
        statement = select(TaskTable).where(TaskTable.task_type == TaskType(task_type))
        db_tasks = self.session.exec(statement).all()
        return [self._map_to_entity(task) for task in db_tasks]
    
    def find_by_tags(self, tags: List[str]) -> List[Task]:
        """根据标签查找任务"""
        conditions = []
        for tag in tags:
            conditions.append(TaskTable.tags.like(f'%"{tag}"%'))
        
        statement = select(TaskTable).where(or_(*conditions))
        db_tasks = self.session.exec(statement).all()
        return [self._map_to_entity(task) for task in db_tasks]
    
    def search(self, query: str) -> List[Task]:
        """搜索任务"""
        search_pattern = f"%{query}%"
        statement = select(TaskTable).where(
            or_(
                TaskTable.title.like(search_pattern),
                TaskTable.description.like(search_pattern)
            )
        )
        db_tasks = self.session.exec(statement).all()
        return [self._map_to_entity(task) for task in db_tasks]
    
    def _apply_filters(self, statement, filters: TaskFilter):
        """应用过滤条件"""
        if filters.status:
            statement = statement.where(TaskTable.status == filters.status)
        
        if filters.priority:
            statement = statement.where(TaskTable.priority == filters.priority)
        
        if filters.task_type:
            statement = statement.where(TaskTable.task_type == filters.task_type)
        
        if filters.search:
            search_pattern = f"%{filters.search}%"
            statement = statement.where(
                or_(
                    TaskTable.title.like(search_pattern),
                    TaskTable.description.like(search_pattern)
                )
            )
        
        if filters.has_parameters:
            statement = statement.where(TaskTable.parameters.isnot(None))
        
        if filters.has_results:
            statement = statement.where(TaskTable.results.isnot(None))
        
        if filters.computation_time_min:
            statement = statement.where(TaskTable.computation_time >= filters.computation_time_min)
        
        if filters.computation_time_max:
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
            task_type=TaskType(db_task.task_type.value),
            priority=Priority(db_task.priority.value),
            status=Status(db_task.status.value),
            created_at=db_task.created_at,
            updated_at=db_task.updated_at,
            due_date=db_task.due_date,
            tags=db_task.get_tags_list(),
            parameters=db_task.get_parameters_dict(),
            results=db_task.get_results_dict(),
            computation_time=db_task.computation_time,
            error_message=db_task.error_message,
            metadata=db_task.get_metadata_dict()
        )