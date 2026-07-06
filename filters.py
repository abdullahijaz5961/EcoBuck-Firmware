"""
filters.py
----------
Data cleaning layer.

Responsibilities:
- Median filter
- Moving average
- Outlier rejection
- Stale data detection

This layer sits between the sensors and the compost state machine.
"""

from collections import deque
from statistics import median
import time

import config


class RollingFilter:
    """
    Rolling filter for one sensor stream.
    """

    def __init__(
        self,
        median_window=config.MEDIAN_WINDOW,
        avg_window=config.MOVING_AVG_WINDOW,
        max_jump=config.OUTLIER_MAX_JUMP_C,
    ):

        self._median_buffer = deque(maxlen=median_window)
        self._average_buffer = deque(maxlen=avg_window)

        self._max_jump = max_jump

        self._last_good_value = None
        self._last_good_time = None

    def push(self, value, quality, timestamp):
        """
        Add one sensor reading into the filter.

        Returns
        -------
        dict
            filtered
            trend_avg
            is_outlier
            quality
        """

        is_outlier = False

        # Ignore bad readings completely
        if quality != "ok" or value is None:

            return {
                "filtered": self.current_median(),
                "trend_avg": self.current_average(),
                "is_outlier": False,
                "quality": quality,
            }

        # Detect sudden jump
        if self._last_good_value is not None:

            difference = abs(value - self._last_good_value)

            if difference > self._max_jump:
                is_outlier = True

        if not is_outlier:

            self._median_buffer.append(value)
            self._average_buffer.append(value)

            self._last_good_value = value
            self._last_good_time = timestamp

        return {
            "filtered": self.current_median(),
            "trend_avg": self.current_average(),
            "is_outlier": is_outlier,
            "quality": "unstable" if is_outlier else "ok",
        }

    def current_median(self):
        """
        Return median value.
        """

        if not self._median_buffer:
            return None

        return round(
            median(self._median_buffer),
            2,
        )

    def current_average(self):
        """
        Return rolling average.
        """

        if not self._average_buffer:
            return None

        average = (
            sum(self._average_buffer)
            / len(self._average_buffer)
        )

        return round(average, 2)

    def seconds_since_last_good(self):
        """
        Time since last successful reading.
        """

        if self._last_good_time is None:
            return None

        return time.time() - self._last_good_time

    def is_stale(self):
        """
        Returns True if the sensor has not
        produced a valid reading recently.
        """

        age = self.seconds_since_last_good()

        if age is None:
            return False

        return age > config.STALE_AFTER_SECONDS

    def reset(self):
        """
        Clear all filter history.
        """

        self._median_buffer.clear()
        self._average_buffer.clear()

        self._last_good_value = None
        self._last_good_time = None