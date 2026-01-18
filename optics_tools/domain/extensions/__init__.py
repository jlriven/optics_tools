"""
扩展模块
"""
from .plugin_interface import Plugin, PluginContext, PluginLifecycle, PluginMetadata
from .computation_interface import ComputationEngine, ComputationResult, ComputationContext, ExtensionPoint
from .extension_points import (
    TaskExtensionPoint,
    ComputationExtensionPoint, 
    VisualizationExtensionPoint,
    ExportExtensionPoint,
    NotificationExtensionPoint
)

__all__ = [
    # 插件接口
    "Plugin",
    "PluginContext",
    "PluginLifecycle",
    "PluginMetadata",
    # 计算接口
    "ComputationEngine",
    "ComputationResult",
    "ComputationContext",
    "ExtensionPoint",
    # 扩展点
    "TaskExtensionPoint",
    "ComputationExtensionPoint",
    "VisualizationExtensionPoint",
    "ExportExtensionPoint",
    "NotificationExtensionPoint"
]