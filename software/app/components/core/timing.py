"""Timing primitives for schedules and countdowns."""

import logging
import math
import time
from dataclasses import dataclass
from typing import Dict, Optional


class UpdateFrequency:
    def __init__(
        self,
        minutes: int = 0,
        seconds: int = 0,
        milliseconds: int = 0,
    ) -> None:
        self._validate_values(minutes, seconds, milliseconds)
        self._minutes = minutes
        self._seconds = seconds
        self._milliseconds = milliseconds

    def __repr__(self) -> str:
        return (
            f"UpdateFrequency(mins={self.minutes}, seconds={self.seconds}, "
            f"milliseconds={self.milliseconds})"
        )

    @staticmethod
    def _validate_values(minutes: int, seconds: int, milliseconds: int) -> None:
        for name, value in (
            ("minutes", minutes),
            ("seconds", seconds),
            ("milliseconds", milliseconds),
        ):
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise TypeError(f"{name} must be a number")
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
            if value < 0:
                raise ValueError(f"{name} must be greater than or equal to 0")

        if seconds > 59:
            raise ValueError(f"Seconds must be between 0-59, not {seconds}")
        if milliseconds > 999:
            raise ValueError("Milliseconds must be between 0-999")
        if minutes == 0 and seconds == 0 and milliseconds == 0:
            raise ValueError("Invalid update frequency of 0 seconds, 0 minutes, 0 milliseconds")

    def to_dict(self) -> Dict[str, int]:
        return {
            "minutes": self.minutes,
            "seconds": self.seconds,
            "milliseconds": self.milliseconds,
        }

    @property
    def minutes(self) -> int:
        return self._minutes

    @minutes.setter
    def minutes(self, value: int) -> None:
        self._validate_values(value, self._seconds, self._milliseconds)
        self._minutes = value

    @property
    def seconds(self) -> int:
        return self._seconds

    @seconds.setter
    def seconds(self, value: int) -> None:
        self._validate_values(self._minutes, value, self._milliseconds)
        self._seconds = value

    @property
    def milliseconds(self) -> int:
        return self._milliseconds

    @milliseconds.setter
    def milliseconds(self, value: int) -> None:
        self._validate_values(self._minutes, self._seconds, value)
        self._milliseconds = value

    @property
    def interval(self) -> float:
        return (
            (self.minutes * 60)
            + self.seconds
            + (self.milliseconds / 1000)
        )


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

    @property
    def is_active(self) -> bool:
        now = time.time()
        return now > self.start and now < self.end
