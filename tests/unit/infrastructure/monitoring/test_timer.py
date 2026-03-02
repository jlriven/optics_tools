"""Unit tests for PerformanceTimer."""

import time
import pytest

from optics_tools.infrastructure.monitoring.timer import PerformanceTimer, TimingResult


@pytest.fixture
def timer():
    return PerformanceTimer("test_operation")


class TestPerformanceTimer:
    """Test PerformanceTimer functionality."""

    def test_initialization(self, timer):
        assert timer.name == "test_operation"
        assert timer._start_time is None
        assert timer._end_time is None
        assert len(timer._results) == 0

    def test_start_and_stop(self, timer):
        timer.start()
        assert timer._start_time is not None

        time.sleep(0.01)

        result = timer.stop()
        assert isinstance(result, TimingResult)
        assert result.duration > 0.005
        assert result.duration < 0.5

    def test_stop_without_start(self, timer):
        with pytest.raises(RuntimeError):
            timer.stop()

    def test_elapsed(self, timer):
        timer.start()
        time.sleep(0.01)

        elapsed = timer.elapsed()
        assert elapsed > 0.005
        assert elapsed < 0.5

    def test_elapsed_without_start(self, timer):
        with pytest.raises(RuntimeError):
            timer.elapsed()

    def test_reset(self, timer):
        timer.start()
        timer.stop()

        timer.reset()
        assert timer._start_time is None
        assert timer._end_time is None

    def test_multiple_measurements(self, timer):
        for i in range(5):
            timer.start()
            time.sleep(0.001)
            timer.stop()

        assert timer.get_measurement_count() == 5

    def test_context_manager(self, timer):
        with timer.time_context():
            time.sleep(0.01)

        assert timer.get_measurement_count() == 1
        assert timer._end_time is not None

    def test_context_manager_with_metadata(self, timer):
        metadata = {"key": "value", "operation": "test"}

        with timer.time_context(metadata=metadata):
            time.sleep(0.01)

        results = timer.get_results()
        assert len(results) == 1
        assert results[0].metadata == metadata

    def test_decorator(self):
        timer = PerformanceTimer("slow_function")

        def slow_function():
            with timer.time_context():
                time.sleep(0.01)
            return "result"

        result = slow_function()
        assert result == "result"
        assert timer.get_measurement_count() == 1

    def test_get_average_duration(self, timer):
        durations = [0.1, 0.2, 0.3]
        for d in durations:
            timer.start()
            time.sleep(0.001)
            timer._results.append(TimingResult(
                duration=d,
                start_time=time.time(),
                end_time=time.time()
            ))

        avg = timer.get_average_duration()
        assert abs(avg - 0.2) < 0.01

    def test_get_min_duration(self, timer):
        durations = [0.1, 0.05, 0.3]
        for d in durations:
            timer._results.append(TimingResult(
                duration=d,
                start_time=time.time(),
                end_time=time.time()
            ))

        min_dur = timer.get_min_duration()
        assert min_dur == 0.05

    def test_get_max_duration(self, timer):
        durations = [0.1, 0.2, 0.3]
        for d in durations:
            timer._results.append(TimingResult(
                duration=d,
                start_time=time.time(),
                end_time=time.time()
            ))

        max_dur = timer.get_max_duration()
        assert max_dur == 0.3

    def test_get_total_duration(self, timer):
        durations = [0.1, 0.2, 0.3]
        for d in durations:
            timer._results.append(TimingResult(
                duration=d,
                start_time=time.time(),
                end_time=time.time()
            ))

        total = timer.get_total_duration()
        assert abs(total - 0.6) < 0.01

    def test_get_results(self, timer):
        timer._results.append(TimingResult(0.1, 1.0, 1.1))
        timer._results.append(TimingResult(0.2, 2.0, 2.2))

        results = timer.get_results()
        assert len(results) == 2
        assert results[0].duration == 0.1
        assert results[1].duration == 0.2

    def test_get_measurement_count_empty(self, timer):
        assert timer.get_measurement_count() == 0

    def test_timing_result(self):
        result = TimingResult(
            duration=0.123,
            start_time=1.0,
            end_time=1.123
        )

        assert result.duration == 0.123
        assert result.start_time == 1.0
        assert result.end_time == 1.123
        assert result.metadata is None
