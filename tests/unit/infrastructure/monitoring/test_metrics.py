"""Unit tests for MetricsCollector."""

import pytest

from optics_tools.infrastructure.monitoring.metrics import (
    MetricsCollector,
    MetricDataPoint,
    MetricSummary
)


@pytest.fixture
def collector():
    return MetricsCollector()


class TestMetricsCollector:
    """Test MetricsCollector functionality."""

    def test_initialization(self, collector):
        assert len(collector._metrics) == 0
        assert collector._max_metrics == 10000
        assert collector.get_total_metric_count() == 0

    def test_record_metric(self, collector):
        collector.record("test_metric", 1.5)

        assert collector.get_metric_count("test_metric") == 1
        assert collector.get_total_metric_count() == 1

    def test_record_multiple_values(self, collector):
        for i in range(5):
            collector.record("test_metric", float(i))

        values = collector.get_metric_values("test_metric")
        assert len(values) == 5
        assert values == [0.0, 1.0, 2.0, 3.0, 4.0]

    def test_record_with_metadata(self, collector):
        metadata = {"key": "value"}
        collector.record("test_metric", 1.5, metadata=metadata)

        points = collector.get_data_points("test_metric")
        assert len(points) == 1
        assert points[0].metadata == metadata

    def test_record_with_tags(self, collector):
        tags = {"env": "test", "version": "1.0"}
        collector.record("test_metric", 1.5, tags=tags)

        points = collector.get_data_points("test_metric")
        assert len(points) == 1
        assert points[0].tags == tags

    def test_increment(self, collector):
        for i in range(3):
            collector.increment("counter")

        values = collector.get_metric_values("counter")
        assert len(values) == 3
        assert all(v == 1.0 for v in values)

    def test_get_metric_values_empty(self, collector):
        values = collector.get_metric_values("nonexistent")
        assert values == []

    def test_get_summary_empty(self, collector):
        summary = collector.get_summary("nonexistent")
        assert summary is None

    def test_get_summary_valid(self, collector):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        for v in values:
            collector.record("test_metric", v)

        summary = collector.get_summary("test_metric")
        assert isinstance(summary, MetricSummary)
        assert summary.name == "test_metric"
        assert summary.count == 5
        assert summary.min_value == 1.0
        assert summary.max_value == 5.0
        assert summary.avg_value == 3.0
        assert summary.total_value == 15.0

    def test_get_summary_std_dev(self, collector):
        import statistics

        values = [1.0, 2.0, 3.0]
        for v in values:
            collector.record("test_metric", v)

        summary = collector.get_summary("test_metric")
        assert summary is not None
        expected_std = statistics.stdev(values)
        assert abs(summary.std_dev - expected_std) < 0.001

    def test_get_all_summaries(self, collector):
        collector.record("metric1", 1.0)
        collector.record("metric2", 2.0)

        summaries = collector.get_all_summaries()
        assert len(summaries) == 2
        assert "metric1" in summaries
        assert "metric2" in summaries

    def test_clear(self, collector):
        collector.record("metric1", 1.0)
        collector.record("metric2", 2.0)

        collector.clear()

        assert collector.get_total_metric_count() == 0
        assert len(collector.get_metric_names()) == 0

    def test_clear_metric(self, collector):
        collector.record("metric1", 1.0)
        collector.record("metric2", 2.0)

        collector.clear_metric("metric1")

        assert collector.get_metric_count("metric1") == 0
        assert collector.get_metric_count("metric2") == 2

    def test_get_metric_names(self, collector):
        collector.record("metric1", 1.0)
        collector.record("metric2", 2.0)
        collector.record("metric3", 3.0)

        names = collector.get_metric_names()
        assert len(names) == 3
        assert set(names) == {"metric1", "metric2", "metric3"}

    def test_max_metrics_limit(self, collector):
        small_collector = MetricsCollector(max_metrics=3)

        for i in range(5):
            small_collector.record("test", float(i))

        values = small_collector.get_metric_values("test")
        assert len(values) == 3
        assert values == [2.0, 3.0, 4.0]

    def test_get_data_points(self, collector):
        for i in range(3):
            collector.record("test", float(i))

        points = collector.get_data_points("test")
        assert len(points) == 3
        assert points[0].value == 0.0
        assert points[1].value == 1.0
        assert points[2].value == 2.0

    def test_get_data_points_with_limit(self, collector):
        for i in range(5):
            collector.record("test", float(i))

        points = collector.get_data_points("test", limit=3)
        assert len(points) == 3
        assert points[0].value == 2.0
        assert points[-1].value == 4.0

    def test_filter_by_time_range(self, collector):
        import time

        collector.record("test", 1.0)
        time.sleep(0.01)
        collector.record("test", 2.0)

        start_time = time.time() - 1.0
        end_time = time.time() + 1.0

        filtered = collector.filter_by_time_range("test", start_time, end_time)
        assert len(filtered) == 2

    def test_filter_by_tags(self, collector):
        tags1 = {"env": "test"}
        tags2 = {"env": "prod"}
        collector.record("test", 1.0, tags=tags1)
        collector.record("test", 2.0, tags=tags2)
        collector.record("test", 3.0, tags=tags1)

        filtered = collector.filter_by_tags("test", {"env": "test"})
        assert len(filtered) == 2
        assert all(f.value in [1.0, 3.0] for f in filtered)

    def test_thread_safety(self, collector):
        import threading

        def add_metrics():
            for i in range(10):
                collector.record("thread_test", float(i))

        threads = [
            threading.Thread(target=add_metrics)
            for _ in range(5)
        ]

        for t in threads:
            t.start()

        for t in threads:
            t.join()

        assert collector.get_metric_count("thread_test") == 50
