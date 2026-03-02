"""Metrics collector for tracking performance data."""

import time
import threading
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
from datetime import datetime, timedelta


@dataclass
class MetricDataPoint:
    """Single metric data point."""
    name: str
    value: float
    timestamp: float
    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[Dict[str, str]] = None


@dataclass
class MetricSummary:
    """Summary statistics for a metric."""
    name: str
    count: int
    min_value: float
    max_value: float
    avg_value: float
    total_value: float
    std_dev: Optional[float] = None


class MetricsCollector:
    """Thread-safe metrics collection and aggregation."""

    def __init__(self, max_metrics: int = 10000):
        self._lock = threading.Lock()
        self._metrics: Dict[str, List[float]] = defaultdict(list)
        self._metadata: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self._timestamps: Dict[str, List[float]] = defaultdict(list)
        self._tags: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        self._max_metrics = max_metrics
        self._total_metrics = 0

    def record(
        self,
        name: str,
        value: float,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        with self._lock:
            if len(self._metrics[name]) >= self._max_metrics:
                self._metrics[name].pop(0)
                self._timestamps[name].pop(0)
                if metadata:
                    self._metadata[name].pop(0)
                if tags:
                    self._tags[name].pop(0)

            self._metrics[name].append(value)
            self._timestamps[name].append(time.time())

            if metadata:
                if name not in self._metadata:
                    self._metadata[name] = []
                self._metadata[name].append(metadata)

            if tags:
                if name not in self._tags:
                    self._tags[name] = []
                self._tags[name].append(tags)

            self._total_metrics += 1

    def record_timing(
        self,
        name: str,
        duration: float,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        self.record(name, duration, metadata, tags)

    def increment(
        self,
        name: str,
        value: float = 1.0,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        self.record(name, value, tags=tags)

    def get_metric_values(self, name: str) -> List[float]:
        with self._lock:
            return self._metrics.get(name, []).copy()

    def get_summary(self, name: str) -> Optional[MetricSummary]:
        with self._lock:
            values = self._metrics.get(name, [])
            if not values:
                return None

            import statistics

            summary = MetricSummary(
                name=name,
                count=len(values),
                min_value=min(values),
                max_value=max(values),
                avg_value=statistics.mean(values),
                total_value=sum(values)
            )

            if len(values) > 1:
                summary.std_dev = statistics.stdev(values)

            return summary

    def get_all_summaries(self) -> Dict[str, MetricSummary]:
        with self._lock:
            summaries = {}
            for name in self._metrics.keys():
                summary = self.get_summary(name)
                if summary:
                    summaries[name] = summary
            return summaries

    def get_data_points(
        self,
        name: str,
        limit: Optional[int] = None
    ) -> List[MetricDataPoint]:
        with self._lock:
            values = self._metrics.get(name, [])
            timestamps = self._timestamps.get(name, [])
            metadata_list = self._metadata.get(name, [])
            tags_list = self._tags.get(name, [])

            points = []
            for i, value in enumerate(values):
                point = MetricDataPoint(
                    name=name,
                    value=value,
                    timestamp=timestamps[i],
                    metadata=metadata_list[i] if i < len(metadata_list) else None,
                    tags=tags_list[i] if i < len(tags_list) else None
                )
                points.append(point)

            if limit:
                points = points[-limit:]

            return points

    def clear(self) -> None:
        with self._lock:
            self._metrics.clear()
            self._timestamps.clear()
            self._metadata.clear()
            self._tags.clear()
            self._total_metrics = 0

    def clear_metric(self, name: str) -> None:
        with self._lock:
            if name in self._metrics:
                del self._metrics[name]
            if name in self._timestamps:
                del self._timestamps[name]
            if name in self._metadata:
                del self._metadata[name]
            if name in self._tags:
                del self._tags[name]

    def get_metric_names(self) -> List[str]:
        with self._lock:
            return list(self._metrics.keys())

    def get_total_metric_count(self) -> int:
        with self._lock:
            return self._total_metrics

    def get_metric_count(self, name: str) -> int:
        with self._lock:
            return len(self._metrics.get(name, []))

    def filter_by_time_range(
        self,
        name: str,
        start_time: float,
        end_time: float
    ) -> List[MetricDataPoint]:
        with self._lock:
            points = self.get_data_points(name)
            return [
                p for p in points
                if start_time <= p.timestamp <= end_time
            ]

    def filter_by_tags(
        self,
        name: str,
        tag_filter: Dict[str, str]
    ) -> List[MetricDataPoint]:
        with self._lock:
            points = self.get_data_points(name)
            return [
                p for p in points
                if p.tags and all(p.tags.get(k) == v for k, v in tag_filter.items())
            ]
