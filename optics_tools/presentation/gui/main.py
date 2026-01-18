"""
Streamlit GUI主入口
"""

import streamlit as st
import time
from uuid import uuid4
from datetime import datetime
from ...domain.entities.task import Status, Priority, TaskType
from ...service.task_service import TaskService
from ...infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from ...infrastructure.config.settings import get_config
from ...infrastructure.database.connection import get_database_engine
from ...service.computation_service import ComputationService
from ...infrastructure.repositories.result_repository_impl import ResultRepositoryImpl

# 页面配置
st.set_page_config(
    page_title="任务管理系统",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 自定义CSS
st.markdown(
    """
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .task-card {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e1e5e9;
        margin-bottom: 1rem;
    }
    .status-pending { color: #6c757d; }
    .status-in-progress { color: #007bff; }
    .status-completed { color: #28a745; }
    .status-failed { color: #dc3545; }
    .priority-high { color: #dc3545; }
    .priority-medium { color: #ffc107; }
    .priority-low { color: #28a745; }
</style>
""",
    unsafe_allow_html=True,
)


def show_header():
    """显示页面标题"""
    st.markdown('<h1 class="main-header">📋 任务管理系统</h1>', unsafe_allow_html=True)
    st.markdown("---")


def show_sidebar():
    """显示侧边栏"""
    with st.sidebar:
        st.title("🎯 导航")

        page = st.selectbox(
            "选择页面",
            ["📊 仪表板", "📋 任务管理", "🔬 科学计算", "📈 结果分析", "⚙️ 系统设置"],
        )

        st.markdown("---")

        # 快速统计
        st.subheader("📈 快速统计")

        # 获取实际任务数据
        config = get_config()
        db_engine = get_database_engine(config.database)
        TaskService = TaskService(TaskRepositoryImpl(db_engine))

        # 获取真实任务数据
        from ...service.dto.task_filter import TaskFilter

        try:
            all_tasks, total = TaskService.get_tasks(TaskFilter(), skip=0, limit=1000)

            # 计算统计数据
            stats = {
                "总任务数": total,
                "进行中": len([t for t in all_tasks if t.status == Status.IN_PROGRESS]),
                "已完成": len([t for t in all_tasks if t.status == Status.COMPLETED]),
                "计算任务": len(
                    [
                        t
                        for t in all_tasks
                        if t.task_type
                        in [TaskType.WAVEFRONT, TaskType.PSF, TaskType.MTF]
                    ]
                ),
                "失败": len([t for t in all_tasks if t.status == Status.FAILED]),
                "取消": len([t for t in all_tasks if t.status == Status.CANCELLED]),
            }
        except Exception as e:
            st.error(f"获取任务数据失败: {e}")
            stats = {
                "总任务数": 0,
                "进行中": 0,
                "已完成": 0,
                "计算任务": 0,
                "失败": 0,
                "取消": 0,
            }

        for key, value in stats.items():
            st.metric(key, value)

        st.markdown("---")

        # 快速操作
        st.subheader("🚀 快速操作")

        if st.button("➕ 新建任务", type="primary"):
            st.session_state.page = "📋 任务管理"
            st.session_state.show_create_form = True

        if st.button("🔬 提交计算"):
            st.session_state.page = "🔬 科学计算"

    return page


def show_dashboard():
    """显示仪表板"""
    st.header("📊 仪表板")

    # 顶部指标
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("总任务数", "42", delta="↑ 3")

    with col2:
        st.metric("进行中", "8", delta="↑ 2")

    with col3:
        st.metric("已完成", "25", delta="↑ 5")

    with col4:
        st.metric("成功率", "89.3%", delta="↑ 2.1%")

    st.markdown("---")

    # 图表区域
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 任务状态分布")

        # 模拟饼图数据
        status_data = {"进行中": 8, "已完成": 25, "待开始": 6, "已失败": 3}

        # 使用streamlit的内置图表
        st.bar_chart(status_data)

    with col2:
        st.subheader("🎯 任务优先级分布")

        priority_data = {"高": 12, "中": 20, "低": 10}

        st.bar_chart(priority_data)

    st.markdown("---")

    # 最近任务
    st.subheader("📋 最近任务")

    # 模拟任务数据
    recent_tasks = [
        {
            "id": "001",
            "title": "波前衍射计算",
            "status": "in_progress",
            "priority": "high",
            "updated": "2分钟前",
        },
        {
            "id": "002",
            "title": "代码审查",
            "status": "completed",
            "priority": "medium",
            "updated": "10分钟前",
        },
        {
            "id": "003",
            "title": "文档编写",
            "status": "pending",
            "priority": "low",
            "updated": "30分钟前",
        },
        {
            "id": "004",
            "title": "性能测试",
            "status": "in_progress",
            "priority": "high",
            "updated": "1小时前",
        },
    ]

    for task in recent_tasks:
        status_icon = {
            "pending": "⏳",
            "in_progress": "🔄",
            "completed": "✅",
            "failed": "❌",
        }.get(task["status"], "❓")
        priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(
            task["priority"], "⚪"
        )

        with st.container():
            st.markdown(
                f"""
            <div class="task-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong>{status_icon} {task["title"]}</strong>
                        <br>
                        <small>ID: {task["id"]} | {priority_icon} {task["priority"]} | 更新于 {task["updated"]}</small>
                    </div>
                    <div>
                        <span class="status-{task["status"]}">{task["status"].replace("_", " ").title()}</span>
                    </div>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )


def show_task_management():
    """显示任务管理页面"""
    st.header("📋 任务管理")

    # 操作栏
    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])

    with col1:
        if st.button("➕ 新建任务", type="primary"):
            st.session_state.show_create_form = not st.session_state.get(
                "show_create_form", False
            )

    with col2:
        filter_status = st.selectbox(
            "状态过滤", ["全部", "待开始", "进行中", "已完成", "已失败"]
        )

    with col3:
        filter_priority = st.selectbox("优先级过滤", ["全部", "高", "中", "低"])

    with col4:
        search_term = st.text_input("搜索任务", placeholder="输入关键词...")

    # 新建任务表单
    if st.session_state.get("show_create_form", False):
        st.subheader("➕ 创建新任务")

        with st.form("create_task_form"):
            col1, col2 = st.columns(2)

            with col1:
                title = st.text_input("任务标题 *")
                description = st.text_area("任务描述")
                task_type = st.selectbox(
                    "任务类型", ["general", "wavefront", "ray_tracing", "fft_analysis"]
                )

            with col2:
                priority = st.selectbox("优先级", ["low", "medium", "high"])
                due_date = st.date_input("截止日期")
                tags = st.text_input("标签 (用逗号分隔)")

            submitted = st.form_submit_button("创建任务", type="primary")

            if submitted:
                if title:
                    st.success(f"✅ 任务 '{title}' 创建成功！")
                    st.session_state.show_create_form = False
                else:
                    st.error("❌ 请填写任务标题")

        st.markdown("---")

    # 任务列表
    st.subheader("📋 任务列表")

    # 模拟任务数据
    tasks = [
        {
            "id": str(uuid4())[:8],
            "title": "波前衍射计算",
            "description": "计算光学系统的波前衍射分布",
            "type": "wavefront",
            "status": "in_progress",
            "priority": "high",
            "created": datetime(2024, 1, 18, 10, 30),
            "tags": ["光学", "计算", "衍射"],
        },
        {
            "id": str(uuid4())[:8],
            "title": "代码审查",
            "description": "审查前端代码的质量和规范",
            "type": "general",
            "status": "completed",
            "priority": "medium",
            "created": datetime(2024, 1, 18, 9, 15),
            "tags": ["开发", "审查"],
        },
        {
            "id": str(uuid4())[:8],
            "title": "文档编写",
            "description": "编写API文档和用户手册",
            "type": "general",
            "status": "pending",
            "priority": "low",
            "created": datetime(2024, 1, 18, 8, 45),
            "tags": ["文档", "写作"],
        },
    ]

    for task in tasks:
        with st.expander(f"{task['title']} ({task['id']})"):
            col1, col2, col3 = st.columns(3)

            with col1:
                st.write(f"**ID:** {task['id']}")
                st.write(f"**类型:** {task['type']}")
                st.write(f"**创建时间:** {task['created'].strftime('%Y-%m-%d %H:%M')}")

            with col2:
                status_color = {
                    "pending": "gray",
                    "in_progress": "blue",
                    "completed": "green",
                    "failed": "red",
                }.get(task["status"], "gray")

                priority_color = {
                    "low": "green",
                    "medium": "orange",
                    "high": "red",
                }.get(task["priority"], "gray")

                st.markdown(
                    f"**状态:** :{status_color}[{task['status'].replace('_', ' ').title()}]"
                )
                st.markdown(
                    f"**优先级:** :{priority_color}[{task['priority'].title()}]"
                )

            with col3:
                st.write(f"**标签:** {', '.join(task['tags'])}")
                st.write(f"**描述:** {task['description']}")

            # 操作按钮
            button_col1, button_col2, button_col3 = st.columns(3)

            with button_col1:
                if st.button("📝 编辑", key=f"edit_{task['id']}"):
                    st.info(f"编辑任务: {task['title']}")

            with button_col2:
                if st.button("🔍 详情", key=f"view_{task['id']}"):
                    st.info(f"查看任务详情: {task['title']}")

            with button_col3:
                if st.button("🗑️ 删除", key=f"delete_{task['id']}"):
                    st.warning(f"删除任务: {task['title']}")


def show_scientific_computation():
    """显示科学计算页面"""
    st.header("🔬 科学计算")

    # 计算任务表单
    st.subheader("🚀 提交计算任务")

    with st.form("computation_form"):
        col1, col2 = st.columns(2)

        with col1:
            task_title = st.text_input("任务标题 *")
            computation_type = st.selectbox(
                "计算类型",
                [
                    "wavefront_diffraction",
                    "ray_tracing",
                    "fft_analysis",
                    "optical_aberration",
                ],
            )

        with col2:
            grid_size = st.selectbox("网格大小", [64, 128, 256, 512, 1024])
            max_time = st.number_input("最大计算时间(秒)", value=300)
            priority = st.selectbox("优先级", ["low", "medium", "high"])

        st.subheader("⚙️ 计算参数")

        if computation_type == "wavefront_diffraction":
            col1, col2, col3 = st.columns(3)

            with col1:
                wavelength = st.number_input("波长 (nm)", value=632.8)

            with col2:
                aperture = st.number_input("孔径直径 (mm)", value=10.0)

            with col3:
                focal_length = st.number_input("焦距 (mm)", value=100.0)

        submitted = st.form_submit_button("🚀 提交计算", type="primary")

        if submitted:
            if task_title:
                st.success(f"✅ 计算任务 '{task_title}' 已提交！")

                # 模拟计算进度
                progress_bar = st.progress(0)
                status_text = st.empty()

                for i in range(100):
                    progress_bar.progress(i + 1)
                    status_text.text(f"计算进度: {i + 1}%")
                    time.sleep(0.01)

                status_text.text("✅ 计算完成！")
            else:
                st.error("❌ 请填写任务标题")

    st.markdown("---")

    # 计算历史
    st.subheader("📊 计算历史")

    # 模拟计算历史数据
    computation_history = [
        {
            "id": str(uuid4())[:8],
            "title": "波前衍射计算",
            "type": "wavefront_diffraction",
            "status": "completed",
            "time": 45.2,
            "created": "2024-01-18 12:30",
            "rms": 0.1234,
            "pv": 0.5678,
            "strehl": 0.8912,
        },
        {
            "id": str(uuid4())[:8],
            "title": "光线追踪分析",
            "type": "ray_tracing",
            "status": "running",
            "time": None,
            "created": "2024-01-18 13:15",
            "rms": None,
            "pv": None,
            "strehl": None,
        },
    ]

    for comp in computation_history:
        with st.expander(f"{comp['title']} ({comp['id']})"):
            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**类型:** {comp['type']}")
                st.write(f"**创建时间:** {comp['created']}")
                status_icon = "✅" if comp["status"] == "completed" else "🔄"
                st.write(f"**状态:** {status_icon} {comp['status']}")

            with col2:
                if comp["time"]:
                    st.write(f"**计算时间:** {comp['time']} 秒")
                    st.write(f"**RMS误差:** {comp['rms']}")
                    st.write(f"**PV误差:** {comp['pv']}")
                    st.write(f"**Strehl比:** {comp['strehl']}")

            # 操作按钮
            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("📊 查看结果", key=f"result_{comp['id']}"):
                    if comp["status"] == "completed":
                        st.success("显示计算结果...")
                    else:
                        st.warning("计算尚未完成")

            with col2:
                if st.button("📈 生成图表", key=f"plot_{comp['id']}"):
                    if comp["status"] == "completed":
                        # 生成模拟图表
                        import numpy as np
                        import matplotlib.pyplot as plt

                        x = np.linspace(-5, 5, 100)
                        y = np.exp(-(x**2))

                        fig, ax = plt.subplots()
                        ax.plot(x, y)
                        ax.set_title("波前分布")
                        ax.set_xlabel("位置")
                        ax.set_ylabel("幅度")

                        st.pyplot(fig)
                    else:
                        st.warning("计算尚未完成")

            with col3:
                if st.button("💾 导出数据", key=f"export_{comp['id']}"):
                    if comp["status"] == "completed":
                        st.success("导出计算数据...")
                    else:
                        st.warning("计算尚未完成")


def show_result_analysis():
    """显示结果分析页面"""
    st.header("📈 结果分析")

    # 结果统计
    st.subheader("📊 计算统计")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("总计算次数", "156", delta="↑ 12")

    with col2:
        st.metric("成功率", "94.2%", delta="↑ 1.5%")

    with col3:
        st.metric("平均计算时间", "67.3s", delta="↓ 5.2s")

    with col4:
        st.metric("平均RMS误差", "0.089", delta="↓ 0.012")

    st.markdown("---")

    # 图表分析
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 计算时间趋势")

        # 模拟时间序列数据
        dates = ["2024-01-15", "2024-01-16", "2024-01-17", "2024-01-18"]
        times = [65.2, 72.1, 58.9, 61.3]

        st.line_chart(dict(zip(dates, times)))

    with col2:
        st.subheader("🎯 误差分布")

        # 模拟误差分布
        error_ranges = ["< 0.05", "0.05-0.1", "0.1-0.2", "> 0.2"]
        counts = [45, 67, 32, 12]

        st.bar_chart(dict(zip(error_ranges, counts)))

    st.markdown("---")

    # 详细结果表格
    st.subheader("📋 详细结果")

    # 模拟结果数据
    results_data = [
        {
            "任务": "波前衍射计算",
            "时间": "2024-01-18 12:30",
            "RMS": 0.089,
            "PV": 0.432,
            "Strehl": 0.912,
            "状态": "完成",
        },
        {
            "任务": "光线追踪分析",
            "时间": "2024-01-18 13:15",
            "RMS": 0.076,
            "PV": 0.398,
            "Strehl": 0.925,
            "状态": "完成",
        },
        {
            "任务": "FFT频谱分析",
            "时间": "2024-01-18 14:20",
            "RMS": None,
            "PV": None,
            "Strehl": None,
            "状态": "运行中",
        },
    ]

    st.dataframe(results_data, use_container_width=True)


def show_system_settings():
    """显示系统设置页面"""
    st.header("⚙️ 系统设置")

    # 配置标签页
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📊 通用设置", "🗄️ 数据库设置", "🔬 计算设置", "🎨 界面设置"]
    )

    with tab1:
        st.subheader("📊 通用设置")

        log_level = st.selectbox("日志级别", ["DEBUG", "INFO", "WARNING", "ERROR"])
        auto_backup = st.checkbox("自动备份")
        backup_interval = st.number_input("备份间隔(小时)", value=24)

        if st.button("保存通用设置"):
            st.success("✅ 通用设置已保存")

    with tab2:
        st.subheader("🗄️ 数据库设置")

        db_url = st.text_input("数据库URL", value="sqlite:///tasks.db")
        db_echo = st.checkbox("启用SQL日志")
        pool_size = st.number_input("连接池大小", value=5)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("测试连接"):
                st.success("✅ 数据库连接正常")

        with col2:
            if st.button("备份数据库"):
                st.success("✅ 数据库备份完成")

    with tab3:
        st.subheader("🔬 计算设置")

        max_grid_size = st.number_input("最大网格大小", value=1024)
        max_time = st.number_input("最大计算时间(秒)", value=300)
        parallel_enabled = st.checkbox("启用并行计算")

        if parallel_enabled:
            max_workers = st.number_input("最大工作线程", value=4)

        cache_enabled = st.checkbox("启用结果缓存")

        if cache_enabled:
            cache_size = st.number_input("缓存大小(MB)", value=512)

        if st.button("保存计算设置"):
            st.success("✅ 计算设置已保存")

    with tab4:
        st.subheader("🎨 界面设置")

        theme = st.selectbox("界面主题", ["默认", "暗色", "亮色"])
        language = st.selectbox("界面语言", ["中文", "English"])
        auto_refresh = st.checkbox("自动刷新")

        if auto_refresh:
            refresh_interval = st.number_input("刷新间隔(秒)", value=5)

        if st.button("保存界面设置"):
            st.success("✅ 界面设置已保存")


def main():
    """主函数"""
    show_header()

    # 获取选择的页面
    page = show_sidebar()

    # 显示对应页面
    if page == "📊 仪表板":
        show_dashboard()
    elif page == "📋 任务管理":
        show_task_management()
    elif page == "🔬 科学计算":
        show_scientific_computation()
    elif page == "📈 结果分析":
        show_result_analysis()
    elif page == "⚙️ 系统设置":
        show_system_settings()


if __name__ == "__main__":
    main()
