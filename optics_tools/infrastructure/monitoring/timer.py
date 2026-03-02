"""Performance timer for measuring execution time."""

import time
from typing import Optional, Callable, ContextManager
from dataclasses import dataclass
from contextlib import contextmanager


@dataclass
class TimingResult:
    """Result of a timing measurement."""
    duration: float
    start_time: float
    end_time: float
    metadata: Optional[dict] = None


class PerformanceTimer:
    """High-resolution timer for performance monitoring."""

    def __init__(self, name: str = "operation"):
        self.name = name
        self._start_time: Optional[float] = None
        self._end_time: Optional[float] = None
        self._results: list[TimingResult] = []

    def start(self) -> None:
        """Start the timer."""
        self._start_time = time.perf_counter()
        self._end_time = None

    def stop(self) -> TimingResult:
        """Stop the timer and return the result."""
        if self._start_time is None:
            raise RuntimeError("Timer must be started before stopping")

        self._end_time = time.perf_counter()
        duration = self._end_time - self._start_time

        result = TimingResult(
            duration=duration,
            start_time=self._start_time,
            end_time=self._end_time
        )
        self._results.append(result)

        return result

    def elapsed(self) -> float:
        """Get elapsed time without stopping the timer."""
        if self._start_time is None:
            raise RuntimeError("Timer must be started first")

        return time.perf_counter() - self._start_time

    def reset(self) -> None:
        """Reset the timer."""
        self._start_time = None
        self._end_time = None

    @contextmanager
    def time_context(self, metadata: Optional[dict] = None) -> ContextManager[TimingResult]:
        """Context manager for timing code blocks."""
        self.start()
        try:
            yield self
        finally:
            result = self.stop()
            if metadata:
                result.metadata = metadata

    @staticmethod
    def measure(func: Callable) -> Callable:
        """Decorator to measure function execution time."""

        def wrapper(*args, **kwargs):
            timer = PerformanceTimer(func.__name__)
            timer.start()
            try:
                result = func(*args, **kwargs)
            finally:
                timing_result = timer.stop()
            return result

        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper

    def get_results(self) -> list[TimingResult]:
        """Get all timing results."""
        return self._results.copy()

    def get_average_duration(self) -> float:
        """Get average duration of all measurements."""
        if not self._results:
            return 0.0
        return sum(r.duration for r in self._results) / len(self._results)

    def get_min_duration(self) -> float:
        """Get minimum duration of all measurements."""
        if not self._results:
            return 0.0
        return min(r.duration for r in self._results)

    def get_max_duration(self) -> float:
        """Get maximum duration of all measurements."""
        if not self._results:
            return 0.0
        return max(r.duration for r in self._results)

    def get_total_duration(self) -> float:
        """Get total duration of all measurements."""
        return sum(r.duration for r in self._results)

    def get_measurement_count(self) -> int:
        """Get number of measurements taken."""
        return len(self._results)
