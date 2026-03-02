"""Performance logger for metrics and timing data."""

import logging
import json
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from contextlib import contextmanager

from .metrics import MetricsCollector
from .timer import PerformanceTimer


class PerformanceLogger:
    """Enhanced logging with performance metrics."""

    def __init__(
        self,
        name: str = "optics_tools",
        log_file: Optional[str] = None,
        level: int = logging.INFO
    ):
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        self._metrics_collector = MetricsCollector()

        handlers = []

        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        handlers.append(console_handler)

        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(level)
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            handlers.append(file_handler)

        self.logger.handlers = handlers

    @contextmanager
    def log_execution(
        self,
        operation: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Context manager to log operation execution."""
        self.logger.info(f"Starting: {operation}")
        timer = PerformanceTimer(operation)
        timer.start()

        try:
            yield timer
        finally:
            duration = timer.stop()
            self.logger.info(
                f"Completed: {operation} (took {duration:.3f}s)"
            )

            self._metrics_collector.record_timing(
                f"{self.name}.{operation}",
                duration.duration,
                metadata
            )

            if metadata:
                log_data = {"operation": operation, "duration": duration.duration}
                log_data.update(metadata)
                self.logger.debug(
                    f"Details: {json.dumps(log_data, default=str)}"
                )

    @staticmethod
    def log_function_call(func):
        """Decorator to log function execution."""

        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            logger.info(f"Calling: {func.__name__}")
            timer = PerformanceTimer(func.__name__)
            timer.start()

            try:
                result = func(*args, **kwargs)
                duration = timer.stop().duration
                logger.info(f"Completed: {func.__name__} (took {duration:.3f}s)")
                return result
            except Exception as e:
                duration = timer.stop().duration
                logger.error(
                    f"Failed: {func.__name__} (took {duration:.3f}s) - {str(e)}"
                )
                raise

        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper

    def log_metric(
        self,
        name: str,
        value: float,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """Log a metric value."""
        self._metrics_collector.record(name, value, metadata, tags)

    def log_timing(
        self,
        name: str,
        duration: float,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log a timing measurement."""
        self._metrics_collector.record_timing(name, duration, metadata)
        self.logger.debug(f"Timing: {name} = {duration:.6f}s")

    def get_metrics_collector(self) -> MetricsCollector:
        """Get the metrics collector instance."""
        return self._metrics_collector

    def info(self, message: str) -> None:
        """Log info message."""
        self.logger.info(message)

    def warning(self, message: str) -> None:
        """Log warning message."""
        self.logger.warning(message)

    def error(self, message: str) -> None:
        """Log error message."""
        self.logger.error(message)

    def debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(message)

    def export_metrics_to_json(
        self,
        file_path: str,
        pretty: bool = True
    ) -> None:
        """Export collected metrics to JSON file."""
        summaries = self._metrics_collector.get_all_summaries()

        data = {
            "export_time": datetime.now().isoformat(),
            "metrics": [
                {
                    "name": s.name,
                    "count": s.count,
                    "min": s.min_value,
                    "max": s.max_value,
                    "avg": s.avg_value,
                    "total": s.total_value,
                    "std_dev": s.std_dev
                }
                for s in summaries.values()
            ]
        }

        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w') as f:
            json.dump(data, f, indent=2 if pretty else None)

        self.logger.info(f"Exported metrics to: {file_path}")

    def export_metrics_to_csv(
        self,
        file_path: str
    ) -> None:
        """Export collected metrics to CSV file."""
        import csv

        summaries = self._metrics_collector.get_all_summaries()

        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'name', 'count', 'min', 'max', 'avg', 'total', 'std_dev'
            ])

            for s in summaries.values():
                writer.writerow([
                    s.name,
                    s.count,
                    f"{s.min_value:.6f}",
                    f"{s.max_value:.6f}",
                    f"{s.avg_value:.6f}",
                    f"{s.total_value:.6f}",
                    f"{s.std_dev:.6f}" if s.std_dev else ""
                ])

        self.logger.info(f"Exported metrics to: {file_path}")

    def print_summary(self) -> None:
        """Print a summary of all collected metrics."""
        summaries = self._metrics_collector.get_all_summaries()

        self.logger.info("=" * 60)
        self.logger.info("Performance Metrics Summary")
        self.logger.info("=" * 60)

        for name, summary in summaries.items():
            self.logger.info(f"\n{name}:")
            self.logger.info(f"  Count:   {summary.count}")
            self.logger.info(f"  Average: {summary.avg_value:.6f}s")
            self.logger.info(f"  Min:     {summary.min_value:.6f}s")
            self.logger.info(f"  Max:     {summary.max_value:.6f}s")
            self.logger.info(f"  Total:   {summary.total_value:.6f}s")
            if summary.std_dev:
                self.logger.info(f"  StdDev:  {summary.std_dev:.6f}s")

        self.logger.info("=" * 60)
