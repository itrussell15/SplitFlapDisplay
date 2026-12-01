"""Timing primitives for schedules and countdowns."""

import logging
import time
from dataclasses import dataclass
from typing import Dict, Optional


class UpdateFrequency:
    def __init__(self, minutes: int = 0, seconds: int = 0) -> None:
        self._minutes = minutes
        self._seconds = seconds

        self.minutes = minutes
        self.seconds = seconds

    def __repr__(self) -> str:
        return f"UpdateFrequency(mins={self.minutes}, seconds={self.seconds})"

    def _check_valid_update(self, minutes: int, seconds: int) -> None:
        if seconds == 0 and minutes == 0:
            raise ValueError("Invalid update frequency of 0 seconds and 0 minutes")

        if seconds < 0 or minutes < 0:
            raise ValueError(
                "Invalid update frequency - values must be greater than 0, "
                f"not minutes: {minutes} seconds: {seconds}"
            )

    def to_dict(self) -> Dict[str, int]:
        return {"minutes": self.minutes, "seconds": self.seconds}

    @property
    def minutes(self) -> int:
        return self._minutes

    @minutes.setter
    def minutes(self, value: int) -> None:
        self._check_valid_update(minutes=value, seconds=self._seconds)
        self._minutes = max(0, value)

    @property
    def seconds(self) -> int:
        return self._seconds

    @seconds.setter
    def seconds(self, value: int) -> None:
        self._check_valid_update(minutes=self._minutes, seconds=value)
        self._seconds = max(0, value)

    @property
    def interval(self) -> Optional[int]:
        return (self.minutes * 60) + self.seconds


@dataclass
class TimeStatus:
    start: Optional[float]
    end: Optional[float]

    def __post_init__(self) -> None:
        self.logger = logging.getLogger(self.__class__.__name__)

    @property
    def remaining(self) -> Optional[float]:
        if self.end is None:
            self.logger.warning("No end time set. Unable to calculate time left")
            return None

        this_time = time.time()
        if this_time >= self.end:
            return 0.0

        return self.end - this_time

    @property
    def elapsed(self) -> float:
        if self.start is None:
            self.logger.warning("No start time set. Unable to calculate time elapsed")
            return None

        this_time = time.time()
        if this_time < self.start:
            return 0.0

        return this_time - self.start

    def to_dict(self) -> Dict[str, float]:
        return {
            "start": self.start,
            "end": self.end,
            "remaining": self.remaining,
            "elapsed": self.elapsed,
        }
