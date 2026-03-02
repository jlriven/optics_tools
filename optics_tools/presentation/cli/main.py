import typer
from typing import Optional, List
from uuid import UUID
from ...domain.entities.task import Task, Status, Priority, TaskType
from ...service.task_service import TaskService
from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from ...infrastructure.config.settings import get_config
from ...infrastructure.database.connection import get_database_engine

app = typer.Typer(name="optics", help="光学工具包命令行界面", no_args_is_help=True)

# SSH远程执行命令
ssh_app = typer.Typer(name="ssh", help="SSH远程执行命令")
app.add_typer(ssh_app, name="ssh", help="SSH远程执行命令")


@app.command()
def hello(
    name: Optional[str] = typer.Argument("World", help="要问候的名字"),
    count: int = typer.Option(1, "--count", "-c", help="重复次数"),
):
    """简单的问候命令"""
    for i in range(count):
        typer.echo(f"Hello {name}!")


# 任务管理命令
tasks_app = typer.Typer(help="任务管理命令")
app.add_typer(tasks_app, name="tasks", help="任务相关操作")


@tasks_app.command("create")
def create_task(
    title: str = typer.Argument(..., help="任务标题"),
    description: Optional[str] = typer.Option(None, "--desc", "-d", help="任务描述"),
    priority: str = typer.Option(
        "medium", "--priority", "-p", help="优先级 (low/medium/high)"
    ),
    type: str = typer.Option(
        "general", "--type", "-t", help="任务类型 (general/wavefront/psf/mtf)"
    ),
    tags: Optional[List[str]] = typer.Option(None, "--tag", help="任务标签"),
):
    """创建新任务"""
    # 转换优先级
    priority_map = {
        "low": Priority.LOW,
        "medium": Priority.MEDIUM,
        "high": Priority.HIGH,
    }
    task_priority = priority_map.get(priority, Priority.MEDIUM)

    # 转换任务类型
    task_type_map = {
        "general": TaskType.GENERAL,
        "wavefront": TaskType.WAVEFRONT,
        "psf": TaskType.PSF,
        "mtf": TaskType.MTF,
    }
    task_type = task_type_map.get(type, TaskType.GENERAL)

    # 初始化服务和数据库
    config = get_config()
    db_engine = get_database_engine(config.database)
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    task_repo = TaskRepositoryImpl(db_manager)
    task_service = TaskService(task_repo)

    # 创建任务
    task_service.create_task(
        title=title,
        description=description,
        task_type=task_type,
        priority=task_priority,
        tags=tags or [],
    )

    typer.echo(f"[OK] 创建任务: {title}")
    if description:
        typer.echo(f"  描述: {description}")
    typer.echo(f"  优先级: {priority}")
    typer.echo(f"  类型: {type}")
    if tags:
        typer.echo(f"  标签: {', '.join(tags)}")


@tasks_app.command("list")
def list_tasks(
    status: Optional[str] = typer.Option(None, "--status", "-s", help="按状态过滤"),
    priority: Optional[str] = typer.Option(
        None, "--priority", "-p", help="按优先级过滤"
    ),
    type: Optional[str] = typer.Option(None, "--type", "-t", help="按类型过滤"),
    limit: int = typer.Option(20, "--limit", "-l", help="显示数量限制"),
):
    """列出任务"""
    # 初始化服务和数据库
    config = get_config()
    db_engine = get_database_engine(config.database)
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    
    task_repo = TaskRepositoryImpl(db_manager)
    task_service = TaskService(task_repo)

    # 转换过滤器
    from ...service.dto.task_filter import TaskFilter

    filters = TaskFilter()

    if status:
        status_map = {
            "pending": Status.PENDING,
            "in_progress": Status.IN_PROGRESS,
            "completed": Status.COMPLETED,
            "failed": Status.FAILED,
            "cancelled": Status.CANCELLED,
        }
        if status in status_map:
            filters.status = status_map[status]

    if priority:
        priority_map = {
            "low": Priority.LOW,
            "medium": Priority.MEDIUM,
            "high": Priority.HIGH,
        }
        if priority in priority_map:
            filters.priority = priority_map[priority]

    if type:
        TaskType_map = {
            "general": TaskType.GENERAL,
            "wavefront": TaskType.WAVEFRONT,
            "psf": TaskType.PSF,
            "mtf": TaskType.MTF,
        }
        if type in TaskType_map:
            filters.task_type = TaskType_map[type]

    # 获取任务
    tasks, total = task_service.get_tasks(filters=filters, skip=0, limit=limit)

    typer.echo("任务列表:")
    if status or priority or type:
        typer.echo(f"  过滤条件: status={status}, priority={priority}, type={type}")
    typer.echo(f"  显示数量: {len(tasks)}/{total}")
    typer.echo("")

    for task in tasks:
        status_icon = {
            "pending": "[P]",
            "in_progress": "[R]",
            "completed": "[C]",
            "failed": "[F]",
            "cancelled": "[X]",
        }.get(task.status.value, "[?]")
        priority_icon = {"low": "[L]", "medium": "[M]", "high": "[H]"}.get(
            task.priority.value, "[N]"
        )
        typer.echo(
            f"  {status_icon} {priority_icon} {task.title} ({str(task.id)[:8]}...)"
        )


@tasks_app.command("show")
def show_task(task_id: str = typer.Argument(..., help="任务ID")):
    """显示任务详情"""
    try:
        # 验证UUID格式
        task_uuid = UUID(task_id)

        # 初始化服务和数据库
        config = get_config()
        from ...infrastructure.database.connection import DatabaseManager
        db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
        task_service = TaskService(TaskRepositoryImpl(db_manager))

        # 获取任务
        Task = task_service.get_task_by_id(task_uuid)

        typer.echo(f"📋 任务详情: {task_id}")
        typer.echo(f"  标题: {Task.title}")
        if Task.description:
            typer.echo(f"  描述: {Task.description}")
        typer.echo(f"  类型: {Task.task_type.value}")
        typer.echo(f"  状态: {Task.status.value}")
        typer.echo(f"  优先级: {Task.priority.value}")
        if Task.tags:
            typer.echo(f"  标签: {', '.join(Task.tags)}")
        typer.echo(f"  创建时间: {Task.created_at}")
        typer.echo(f"  更新时间: {Task.updated_at}")
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")


@tasks_app.command("show")
def show_task(task_id: str = typer.Argument(..., help="任务ID")):
    """显示任务详情"""
    try:
        # 验证UUID格式
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_engine = get_database_engine(config.database)
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    # 获取任务
    Task = task_service.get_task_by_id(task_uuid)
    
    if Task is None:
        typer.echo(f"❌ 任务不存在: {task_id}")
        raise typer.Exit(code=1)
    
    # 显示任务信息
    typer.echo(f"📋 任务详情: {task_id}")
    typer.echo(f"  标题: {Task.title}")
    if Task.description:
        typer.echo(f"  描述: {Task.description}")
    typer.echo(f"  类型: {Task.task_type.value}")
    typer.echo(f"  状态: {Task.status.value}")
    typer.echo(f"  优先级: {Task.priority.value}")
    if Task.tags:
        typer.echo(f"  标签: {', '.join(Task.tags)}")
    typer.echo(f"  创建时间: {Task.created_at}")
    typer.echo(f"  更新时间: {Task.updated_at}")


@tasks_app.command("start")
def start_task(task_id: str = typer.Argument(..., help="任务ID")):
    """启动任务"""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        Task = task_service.start_task(task_uuid)
        typer.echo(f"✅ 任务已启动: {task_id}")
        typer.echo(f"  当前状态: {Task.status.value}")
        if Task.started_at:
            typer.echo(f"  启动时间: {Task.started_at}")
    except ValueError as e:
        typer.echo(f"❌ 启动失败: {e}")
        raise typer.Exit(code=1)


@tasks_app.command("pause")
def pause_task(task_id: str = typer.Argument(..., help="任务ID")):
    """暂停任务"""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        Task = task_service.pause_task(task_uuid)
        typer.echo(f"✅ 任务已暂停: {task_id}")
        typer.echo(f"  当前状态: {Task.status.value}")
    except ValueError as e:
        typer.echo(f"❌ 暂停失败: {e}")
        raise typer.Exit(code=1)


@tasks_app.command("resume")
def resume_task(task_id: str = typer.Argument(..., help="任务ID")):
    """恢复任务"""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        Task = task_service.resume_task(task_uuid)
        typer.echo(f"✅ 任务已恢复: {task_id}")
        typer.echo(f"  当前状态: {Task.status.value}")
    except ValueError as e:
        typer.echo(f"❌ 恢复失败: {e}")
        raise typer.Exit(code=1)


@tasks_app.command("cancel")
def cancel_task(task_id: str = typer.Argument(..., help="任务ID")):
    """取消任务"""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        Task = task_service.cancel_task(task_uuid, "用户取消")
        typer.echo(f"✅ 任务已取消: {task_id}")
        typer.echo(f"  当前状态: {Task.status.value}")
    except ValueError as e:
        typer.echo(f"❌ 取消失败: {e}")
        raise typer.Exit(code=1)


@tasks_app.command("complete")
def complete_task(task_id: str = typer.Argument(..., help="任务ID")):
    """完成任务"""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    computation_time: float = typer.Option(None, "--time", help="计算时间（秒）", default=0.0)
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        Task = task_service.complete_task(task_uuid, computation_time)
        typer.echo(f"✅ 任务已完成: {task_id}")
        typer.echo(f"  当前状态: {Task.status.value}")
        if Task.completed_at:
            typer.echo(f"  完成时间: {Task.completed_at}")
        typer.echo(f"  计算时间: {Task.computation_time} 秒")
    except ValueError as e:
        typer.echo(f"❌ 完成失败: {e}")
        raise typer.Exit(code=1)


@tasks_app.command("fail")
def fail_task(task_id: str = typer.Argument(..., help="任务ID")):
    """标记任务失败"""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    error_message: str = typer.Option(None, "--message", "-m", help="错误消息")
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        Task = task_service.fail_task(task_uuid, error_message)
        typer.echo(f"✅ 任务已标记为失败: {task_id}")
        typer.echo(f"  当前状态: {Task.status.value}")
        if Task.failed_at:
            typer.echo(f"  失败时间: {Task.failed_at}")
        if Task.error_message:
            typer.echo(f"  错误: {Task.error_message}")
    except ValueError as e:
        typer.echo(f"❌ 标记失败: {e}")
        raise typer.Exit(code=1)


@tasks_app.command("delete")
def delete_task(task_id: str = typer.Argument(..., help="任务ID")):
    """删除任务"""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        typer.echo(f"❌ 无效的任务ID: {task_id}")
        raise typer.Exit(code=1)
    
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        success = task_service.delete_task(task_uuid)
        if success:
            typer.echo(f"✅ 任务已删除: {task_id}")
        else:
            typer.echo(f"❌ 删除失败: {task_id}")
            raise typer.Exit(code=1)
    except ValueError as e:
        typer.echo(f"❌ 删除失败: {e}")
        raise typer.Exit(code=1)


@tasks_app.command("search")
def search_tasks(query: str = typer.Argument(..., help="搜索查询")):
    """搜索任务"""
    # 初始化服务和数据库
    config = get_config()
    from ...infrastructure.database.connection import DatabaseManager
    db_manager = DatabaseManager(config.database.url if config.database and config.database.url else "sqlite:///./tasks.db")
    from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
    task_repo = TaskRepositoryImpl(db_manager)
    from ...service.task_service import TaskService
    task_service = TaskService(task_repo)
    
    try:
        tasks = task_repo.search(query)
        if tasks:
            typer.echo(f"🔍 搜索 '{query}' 找到 {len(tasks)} 个结果:")
            for task in tasks:
                status_icon = {"pending": "[P]", "in_progress": "[R]", "completed": "[C]", "failed": "[F]", "cancelled": "[X]"}
                typer.echo(f"  {status_icon.get(task.status.value, "[?]")} {task.title} ({task.id})")
        else:
            typer.echo(f"🔍 搜索 '{query}' 未找到结果")
    except Exception as e:
        typer.echo(f"❌ 搜索失败: {e}")


if __name__ == "__main__":
    exit_code = app()
    sys.exit(exit_code)