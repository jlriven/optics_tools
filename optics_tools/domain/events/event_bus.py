"""
事件总线
"""
from typing import Dict, List, Callable, Any, Optional
from threading import Lock
from datetime import datetime
import logging

from .task_events import TaskEvent
from .computation_events import ComputationEvent


class EventBus:
    """事件总线"""
    
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._lock = Lock()
        self._logger = logging.getLogger(__name__)
    
    def subscribe(self, event_type: str, handler: Callable[[Any], None]) -> None:
        """订阅事件"""
        with self._lock:
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            self._handlers[event_type].append(handler)
        
        self._logger.debug(f"Subscribed handler for event type: {event_type}")
    
    def unsubscribe(self, event_type: str, handler: Callable[[Any], None]) -> bool:
        """取消订阅事件"""
        with self._lock:
            if event_type in self._handlers:
                try:
                    self._handlers[event_type].remove(handler)
                    self._logger.debug(f"Unsubscribed handler for event type: {event_type}")
                    return True
                except ValueError:
                    pass
        return False
    
    def publish(self, event: TaskEvent | ComputationEvent) -> None:
        """发布事件"""
        event_type = event.event_type
        handlers = []
        
        with self._lock:
            if event_type in self._handlers:
                handlers = self._handlers[event_type].copy()
        
        if handlers:
            self._logger.debug(f"Publishing event {event_type} to {len(handlers)} handlers")
            
            for handler in handlers:
                try:
                    handler(event)
                except Exception as e:
                    self._logger.error(f"Error in event handler for {event_type}: {e}")
        else:
            self._logger.debug(f"No handlers for event type: {event_type}")
    
    def publish_async(self, event: TaskEvent | ComputationEvent) -> None:
        """异步发布事件"""
        import threading
        
        def publish_in_thread():
            self.publish(event)
        
        thread = threading.Thread(target=publish_in_thread, daemon=True)
        thread.start()
    
    def get_subscribed_events(self) -> List[str]:
        """获取所有订阅的事件类型"""
        with self._lock:
            return list(self._handlers.keys())
    
    def get_handler_count(self, event_type: str) -> int:
        """获取指定事件类型的处理器数量"""
        with self._lock:
            return len(self._handlers.get(event_type, []))
    
    def clear_handlers(self, event_type: Optional[str] = None) -> None:
        """清除处理器"""
        with self._lock:
            if event_type:
                if event_type in self._handlers:
                    self._handlers[event_type].clear()
                    self._logger.debug(f"Cleared handlers for event type: {event_type}")
            else:
                self._handlers.clear()
                self._logger.debug("Cleared all event handlers")


# 全局事件总线实例
_event_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """获取全局事件总线实例"""
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus


def publish_event(event: TaskEvent | ComputationEvent) -> None:
    """发布事件的便捷函数"""
    get_event_bus().publish(event)


def subscribe_event(event_type: str, handler: Callable[[Any], None]) -> None:
    """订阅事件的便捷函数"""
    get_event_bus().subscribe(event_type, handler)


def unsubscribe_event(event_type: str, handler: Callable[[Any], None]) -> bool:
    """取消订阅事件的便捷函数"""
    return get_event_bus().unsubscribe(event_type, handler)