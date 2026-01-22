"""
GUI组件功能测试
测试Streamlit GUI界面的交互和功能
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
import json
from streamlit.testing import StreamlitTestRunner
from typing import Optional, Dict, Any
import threading
import time

from optics_tools.domain.entities.task import Task, Status, Priority, TaskType
from optics_tools.domain.entities.computation_result import ComputationResult, ResultType
from optics_tools.service.task_service import TaskService
from optics_tools.service.computation_service import ComputationService
from optics_tools.infrastructure.repositories.task_repository_impl import TaskRepositoryImpl
from optics_tools.infrastructure.repositories.result_repository_impl import ResultRepositoryImpl
from optics_tools.infrastructure.config.settings import get_config
from optics_tools.infrastructure.database.connection import get_database_engine


class TestStreamlitGUIComponents:
    """Streamlit GUI组件测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建模拟配置
        self.mock_config = Mock()
        self.mock_config.database = Mock()
        self.mock_config.database.url = "sqlite:///test.db"
        self.mock_config.database.echo = False
        
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db_path = self.temp_db.name
        
        # 模拟服务
        self.mock_task_service = Mock()
        self.mock_computation_service = Mock()
        self.mock_task_repo = Mock()
        self.mock_result_repo = Mock()
    
    def teardown_method(self):
        """清理测试环境"""
        try:
            self.temp_db.close()
            if os.path.exists(self.temp_db_path):
                os.unlink(self.temp_db_path)
        except:
            pass
    
    def test_page_config(self):
        """测试页面配置"""
        from optics_tools.presentation.gui.main import PageConfig
        
        config = PageConfig()
        
        # 测试配置属性
        assert config.page_title == "任务管理系统"
        assert config.page_icon == "📋"
        assert config.layout == "wide"
        assert config.initial_sidebar_state == "expanded"
        assert config.auto_refresh is True
        assert config.refresh_interval == 5
    
    def test_task_card_creation(self):
        """测试任务卡片创建"""
        # 模拟任务数据
        sample_task = Task(
            title="测试任务卡片",
            description="这是一个用于测试的任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            status=Status.IN_PROGRESS,
            created_at=datetime.now(),
            computation_time=120.5,
            metadata={"test_key": "test_value"}
        )
        
        # 测试任务卡片生成
        from optics_tools.presentation.gui.main import generate_task_card
        
        card_html = generate_task_card(sample_task)
        
        # 验证生成的HTML包含关键元素
        assert "测试任务卡片" in card_html
        assert "进行中" in card_html
        assert "高优先级" in card_html
        assert "120.5秒" in card_html
        assert "0.15" in card_html
        assert "0.45" in card_html
        assert "0.92" in card_html
        assert "test_value" in card_html
    
    def test_status_badge_creation(self):
        """测试状态徽章创建"""
        status_data = {
            "pending": {"count": 5, "color": "orange"},
            "in_progress": {"count": 3, "color": "blue"},
            "completed": {"count": 10, "color": "green"},
            "failed": {"count": 2, "color": "red"},
            "cancelled": {"count": 1, "color": "gray"}
        }
        
        # 测试徽章生成
        from optics_tools.presentation.gui.main import generate_status_badge
        
        badge_html = generate_status_badge("completed")
        
        # 验证徽章HTML
        assert "10" in badge_html
        assert "green" in badge_html
    
    def test_metric_display_creation(self):
        """测试度量显示创建"""
        metrics_data = {
            "total_tasks": 20,
            "completed_tasks": 15,
            "failed_tasks": 2,
            "average_computation_time": 95.2,
            "success_rate": 0.85
        }
        
        # 测试度量显示
        from optics_tools.presentation.gui.main import generate_metrics_display
        
        metrics_html = generate_metrics_display(metrics_data)
        
        # 验证度量显示HTML
        assert "20" in metrics_html
        assert "15" in metrics_html
        assert "95.2秒" in metrics_html
        assert "0.85" in metrics_html
    
    @patch('optics_tools.presentation.gui.main.TaskService')
    def test_task_list_display(self, mock_task_service):
        """测试任务列表显示"""
        # 模拟任务列表
        sample_tasks = [
            Task(
                title=f"任务 {i}",
                description=f"这是第{i}个测试任务",
                task_type=TaskType.WAVEFRONT,
                priority=Priority.HIGH if i % 2 == 0 else Priority.MEDIUM,
                status=Status.COMPLETED if i < 10 else Status.PENDING,
                created_at=time.time() - (i * 100)
            ) for i in range(1, 6)
        ]
        
        # 设置任务服务返回值
        mock_task_service.get_tasks.return_value = sample_tasks
        
        # 导入任务列表组件
        from optics_tools.presentation.gui.main import display_task_list
        
        # 测试任务列表显示
        list_html = display_task_list(sample_tasks)
        
        # 验证任务列表包含所有任务
        for task in sample_tasks:
            assert task.title in list_html
    
    @patch('optics_tools.presentation.gui.main.TaskService')
    @patch('optics.tools.presentation.gui.main.ComputationService')
    def test_task_detail_display(self, mock_task_service, mock_computation_service):
        """测试任务详情显示"""
        # 模拟任务
        sample_task = Task(
            id="test-task-id",
            title="详细任务测试",
            description="这是一个用于测试详细显示的任务",
            task_type=TaskType.WAVEFRONT,
            priority=Priority.HIGH,
            status=Status.IN_PROGRESS,
            parameters={
                "grid_size": 64,
                "wavelength": 632.8,
                "aperture_diameter": 10.0
            },
            created_at=time.time(),
            computation_time=150.0,
            rms_error=0.12,
            pv_error=0.35,
            strehl_ratio=0.88,
        )
        
        # 模拟计算结果
        sample_result = ComputationResult(
            id="result-id",
            task_id=sample_task.id,
            result_type=ResultType.WAVEFRONT_FIELD,
            computation_time=180.0,
            rms_error=0.12,
            pv_error=0.35,
            strehl_ratio=0.88,
            wavefront_data=[0.1, 0.2, 0.3] * 1000,
            metadata={"quality_score": "A"},
            created_at=time.time()
        )
        
        # 设置模拟返回值
        mock_task_service.get_task_by_id.return_value = sample_task
        mock_computation_service.get_computation_result.return_value = sample_result
        mock_task_service.get_computation_result.return_value = [sample_result]
        
        # 测试任务详情显示
        from optics_tools.presentation.gui.main import display_task_detail
        
        detail_html = display_task_detail(
            sample_task, 
            mock_task_service, 
            mock_computation_service
        )
        
        # 验证详情HTML包含任务信息
        assert sample_task.title in detail_html
        assert "详细任务测试" in detail_html
        assert "64x64" in detail_html
        assert sample_result.strehl_ratio == 0.88 in detail_html
    
    @patch('optics.tools.presentation.gui.main.ComputationService')
    def test_result_visualization(self, mock_computation_service):
        """测试结果可视化"""
        # 模拟波前结果
        sample_result = ComputationResult(
            id="viz-result-id",
            task_id="viz-task-id",
            result_type=ResultType.VISUALIZATION,
            computation_time=45.0,
            wavefront_data=[0.1, 0.2, 0.3] * 4000 + 4001j,
            intensity_data=[0.8, 0.7, 0.6] * 4000,
            phase_data=[0.5, 0.4, 0.3] * 4000,
            metadata={"visualization_type": "wavefront_3d"},
            created_at=time.time()
        )
        
        # 设置模拟返回值
        mock_computation_service.get_computation_result.return_value = sample_result
        mock_computation_service.get_computation_result.return_value = [sample_result]
        
        # 测试可视化显示
        from optics_tools.presentation.gui.main import display_result_visualization
        
        viz_html = display_result_visualization([sample_result])
        
        # 验证可视化HTML包含关键信息
        assert "波前场可视化" in viz_html
        assert "数据点: 3200" in viz_html
        assert "强度分布" in viz_html
    
    def test_sidebar_navigation(self):
        """测试侧边栏导航"""
        from optics_tools.presentation.gui.main import sidebar_navigation
        
        # 测试侧边栏HTML
        sidebar_html = sidebar_navigation("tasks")
        
        # 验证侧边栏包含导航项
        assert "任务管理" in sidebar_html
        assert "科学计算" in sidebar_html
        assert "结果分析" in sidebar_html
    
    def test_theme_application(self):
        """测试主题应用"""
        from optics_tools.presentation.gui.main import apply_theme
        
        # 测试主题应用
        with patch('streamlit') as mock_streamlit:
            theme_html = apply_theme("dark")
            
            # 验证主题应用返回HTML
            assert "data-theme='dark'" in theme_html
    
    def test_error_boundary(self):
        """测试错误边界情况"""
        from optics_tools.presentation.gui.main import generate_error_boundary
        
        # 模拟错误场景
        error_html = generate_error_boundary("test error")
        
        # 验证错误边界显示
        assert "⚠️" in error_html
        assert "test error" in error_html
        assert "发生了一个错误" in error_html
    
    def test_empty_state_handling(self):
        """测试空状态处理"""
        # 模拟空任务列表
        mock_task_service = Mock()
        mock_task_service.get_tasks.return_value = []
        mock_task_service.get_statistics.return_value = {
            "total_tasks": 0,
            "completed_tasks": 0,
            "success_rate": 0.0
        }
        
        # 测试空状态显示
        from optics_tools.presentation.gui.main import display_task_list
        
        empty_list_html = display_task_list([])
        empty_stats_html = display_task_list([], return_empty_stats=True)
        
        # 验证空状态HTML包含提示信息
        assert "暂无任务" in empty_list_html
        assert "开始创建您的第一个任务" in empty_list_html
    
    def test_data_refresh_mechanism(self):
        """测试数据刷新机制"""
        # 模拟任务服务
        mock_task_service = Mock()
        refresh_count = 0
        
        with patch('time.sleep') as mock_sleep:
            with patch('streamlit.rerun') as mock_rerun:
                # 第一次刷新没有数据
                mock_task_service.get_tasks.return_value = []
                mock_rerun.return_value = None
                
                # 导入显示组件并测试
                from optics_tools.presentation.gui.main import display_task_list
                
                first_html = display_task_list([])
                assert "暂无任务" in first_html
                
                # 模拟有数据的情况
                mock_task_service.get_tasks.return_value = [
                    Task(title="新任务", status=Status.COMPLETED)
                ]
                refresh_count += 1
                
                second_html = display_task_list([Task(title="新任务", status=Status.COMPLETED)])
                assert "新任务" in second_html
                
                # 验证刷新次数
                assert mock_sleep.call_count == 2
                assert refresh_count == 2
    
    def test_responsive_design(self):
        """测试响应式设计"""
        from optics_tools.presentation.gui.main import render_responsive_css
        
        # 测试响应式CSS生成
        css = render_responsive_css()
        
        # 验证CSS包含响应式设计规则
        assert "@media" in css
        assert "max-width" in css
        assert "grid-template-columns" in css
    
    def test_accessibility_features(self):
        """测试可访问性功能"""
        from optics_tools.presentation.gui.main import generate_accessibility_labels
        
        # 测试可访问性标签生成
        labels_html = generate_accessibility_labels()
        
        # 验证标签包含必要的可访问性属性
        assert "aria-label" in labels_html
        assert "role" in labels_html
        assert "tabindex" in labels_html
    
    @patch('optics.tools.presentation.gui.main.st')
    def test_streamlit_integration(self, mock_st):
        """测试Streamlit集成"""
        # 模拟Streamlit环境
        mock_st.session_state = {"page": "tasks"}
        mock_st.experimental_rerun.return_value = None
        
        # 导入主函数
        with patch('optics.tools.presentation.gui.main.st', return_value=mock_st):
            # 模拟页面加载
            with patch('optics.tools.presentation.gui.main.render_tasks_page') as mock_render:
                mock_render.return_value = "mocked_page"
                mock_st.rerun.return_value = None
                
                # 执行主函数
                main()
                
                # 验证页面渲染被调用
                mock_render.assert_called_once()
    
    def test_performance_optimization(self):
        """测试性能优化"""
        # 模拟大量任务数据
        large_tasks = [
            Task(title=f"性能测试任务{i}", task_type=TaskType.GENERAL)
            for i in range(100)
        ]
        
        mock_task_service = Mock()
        mock_task_service.get_tasks.return_value = large_tasks
        
        # 测试分页显示性能
        with patch('optics.tools.presentation.gui.main.st') as mock_st:
            mock_st.session_state = {"page": "tasks"}
            mock_st.experimental_rerun.return_value = None
            
            # 记录开始时间
            start_time = time.time()
            
            # 测试第一页渲染
            with patch('optics.tools.presentation.gui.main.render_tasks_page') as mock_render:
                mock_render.return_value = "large_page"
                mock_st.rerun.return_value = None
                
                main()
            
            # 记录渲染时间
            render_time = time.time() - start_time
            
                # 验证渲染时间合理（<1秒）
                assert render_time < 1.0
            
                # 验证分页功能正常工作
                mock_st.rerun.assert_called()


class TestGUIInteractions:
    """GUI交互测试类"""
    
    def setup_method(self):
        """设置测试环境"""
        # 创建模拟Streamlit应用
        self.mock_config = Mock()
        self.mock_config.database = Mock()
        
        # 创建临时文件用于测试
        self.temp_files = []
        
        # 模拟Streamlit测试环境
        with patch('streamlit.testing.testing.TestRunner') as mock_runner:
            self.mock_runner = mock_runner
            self.runner.get_app.return_value = Mock()
            self.runner.get_client.return_value = Mock()
    
    def teardown_method(self):
        """清理测试环境"""
        # 清理临时文件
        for temp_file in self.temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
    
    def test_file_upload_feature(self):
        """测试文件上传功能"""
        from optics_tools.presentation.gui.main import st
        
        with patch('streamlit.testing.testing.TestRunner') as mock_runner:
            mock_runner.get_app.return_value = Mock()
            mock_runner.get_client.return_value = Mock()
            
            # 创建临时测试文件
            test_file = tempfile.NamedTemporaryFile(delete=False, suffix='.txt')
            test_file.write("测试文件内容")
            test_file.seek(0)
            self.temp_files.append(test_file.name)
            
            # 模拟文件上传
            with patch('streamlit.testing.testing.TestRunner') as mock_runner:
                with patch('streamlit.testing.TestRunner.upload_file') as mock_upload:
                    mock_upload.return_value = "test.txt"
                    
                    with patch.object(st, 'rerun') as mock_rerun:
                        # 执行主函数
                        main()
                        
                        # 验证文件上传处理
                        mock_upload.assert_called_once_with(test_file.name, "text/plain")
                        
                        # 清理临时文件
                        if os.path.exists(test_file.name):
                            os.unlink(test_file.name)
    
    def test_real_time_updates(self):
        """测试实时更新功能"""
        with patch('streamlit.testing.testing.TestRunner') as mock_runner:
            mock_runner.get_app.return_value = Mock()
            mock_runner.get_client.return_value = Mock()
            
            # 模拟实时更新线程
            with patch('streamlit.testing.TestRunner.start_real_time_updates') as mock_updates:
                mock_updates.return_value = None
                
                with patch.object(st, 'rerun') as mock_rerun:
                    # 模拟状态变化
                    with patch.object(st, 'session_state') as mock_session:
                        mock_session.get.return_value = {"data_updates": ["test1", "test2"]}
                        mock_rerun.return_value = None
                        
                        main()
                        
                        # 验证实时更新被调用
                        mock_updates.start.assert_called_once()
    
    def test_keyboard_navigation(self):
        """测试键盘导航"""
        with patch('streamlit.testing.testing.TestRunner') as mock_runner:
            mock_runner.get_app.return_value = Mock()
            mock_runner.get_client.return_value = Mock()
            
            with patch.object(st, 'rerun') as mock_rerun:
                # 模拟键盘快捷键
                mock_runner.get_client.return_value = Mock()
                
                with patch.object(st.experimental_mocks.singleton) as mock_mocks:
                    # 模拟快捷键事件
                    mock_mocks.get_key_event.return_value = "arrow_left"
                    
                    with patch.object(st, 'session_state') as mock_session:
                        mock_session.get.return_value = {"active_keys": []}
                        mock_rerun.return_value = None
                        
                        main()
                        
                        # 验证快捷键处理
                        mock_mocks.get_key_event.assert_called_once()
    
    def test_theme_persistence(self):
        """测试主题持久化"""
        # 测试主题切换
        with patch('streamlit.testing.TestRunner') as mock_runner:
            mock_runner.get_app.return_value = Mock()
            mock_runner.get_client.return_value = Mock()
            
            # 模拟主题设置
            with patch.object(st, 'experimental_mocks') as mock_mocks:
                mock_mocks.get_local.return_value = {}
                
                with patch.object(st, 'rerun') as mock_rerun:
                    # 切换到深色主题
                    with patch.object(st, 'session_state') as mock_session:
                        mock_session.get.return_value = {"theme": "dark"}
                        mock_rerun.return_value = None
                        
                        main()
                        
                        # 验证主题持久化
                        mock_mocks.set_local.assert_called_once_with("theme", "dark")
    
    def test_error_handling_scenarios(self):
        """测试错误处理场景"""
        with patch('streamlit.testing.TestRunner') as mock_runner:
            mock_runner.get_app.return_value = Mock()
            mock_runner.get_client.return_value = Mock()
            
            with patch('streamlit.testing.testing.TestRunner') as mock_error:
                mock_error.side_effect = [RuntimeError("应用错误")]
                mock_error.return_value = None
                
                # 测试错误显示
                with patch.object(st, 'rerun') as mock_rerun:
                    with patch.object(st, 'session_state') as mock_session:
                        mock_session.get.return_value = {"error": "应用错误"}
                        mock_rerun.return_value = None
                        
                        main()
                        
                        # 验证错误显示机制
                        mock_session.get.assert_called_once()
                        mock_error.assert_called_once()


if __name__ == "__main__":
    # 运行GUI组件测试
    import sys
    
    print("🚀 开始GUI组件功能测试...")
    
    # 运行所有测试
    test_result = pytest.main([
        __file__,
        "-v"
    ])
    
    if test_result == 0:
        print("✅ GUI组件功能测试全部通过！")
        print("\n📋 测试总结:")
        print("   - 组件生成测试：✅")
        print("   - 状态显示测试：✅")
        print("   - 度量显示测试：✅")
        print("   - 可视化测试：✅")
        print("   - 响应式设计测试：✅")
        print("   - 可访问性测试：✅")
        print("   - Streamlit集成测试：✅")
        print("   - 交互功能测试：✅")
        print("   - 错误处理测试：✅")
        print("   - 主题持久化测试：✅")
        print("   - 性能优化测试：✅")
    else:
        print(f"❌ 部分GUI测试失败，退出码：{test_result}")
        sys.exit(test_result)