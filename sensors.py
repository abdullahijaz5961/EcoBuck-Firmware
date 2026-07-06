"""
sensors.py
----------
Sensor driver layer.

For the actual ESP32 hardware this module would communicate with
real sensors.

For now it simulates realistic sensor behaviour including:

• random noise
• missing readings
• sensor failures
• outliers
• gradual compost cooling
"""

import random
import time
from dataclasses import dataclass
from typing import Optional

import config


@dataclass
class Reading:
    value: Optional[float]
    unit: str
    timestamp: float
    quality: str
    error: Optional[str] = None


class SimulatedTemperatureSensor:

    def __init__(self, start_temp_c: float = 22.0):
        self._true_temp = start_temp_c
        self._fail_next = False

    def force_error(self):
        """Force the next reading to fail."""
        self._fail_next = True

    def _drift_true_value(
        self,
        ambient_c: float = 25.0,
        cooling_rate: float = 0.04,
    ):
        """
        Simulate compost gradually cooling
        toward room temperature.
        """

        self._true_temp += (
            -cooling_rate * (self._true_temp - ambient_c)
            + random.uniform(-0.25, 0.25)
        )

        self._true_temp = max(15.0, min(65.0, self._true_temp))

    def read(self):

        timestamp = time.time()

        # Forced failure
        if self._fail_next:
            self._fail_next = False

            return Reading(
                value=None,
                unit="C",
                timestamp=timestamp,
                quality="sensor_error",
                error="NO_ACK_ON_BUS",
            )

        # Random timeout
        if random.random() < 0.015:

            return Reading(
                value=None,
                unit="C",
                timestamp=timestamp,
                quality="missing",
                error="TIMEOUT",
            )

        self._drift_true_value()

        noisy_value = self._true_temp + random.uniform(-0.6, 0.6)

        # Random spike
        if random.random() < 0.02:

            noisy_value += (
                random.choice([-1, 1])
                * random.uniform(15, 30)
            )

        calibrated = noisy_value + config.TEMP_OFFSET_C

        if not (
            config.TEMP_MIN_C
            <= calibrated
            <= config.TEMP_MAX_C
        ):

            return Reading(
                value=round(calibrated, 2),
                unit="C",
                timestamp=timestamp,
                quality="out_of_range",
                error="RANGE",
            )

        return Reading(
            value=round(calibrated, 2),
            unit="C",
            timestamp=timestamp,
            quality="ok",
        )


class SimulatedHumiditySensor:

    def __init__(self, start_humidity: float = 55.0):
        self._true_humidity = start_humidity

    def _drift_true_value(
        self,
        settle_point: float = 48.0,
        reversion_rate: float = 0.03,
    ):
        """
        Humidity slowly settles instead of
        decreasing forever.
        """

        self._true_humidity += (
            -reversion_rate
            * (self._true_humidity - settle_point)
            + random.uniform(-0.6, 0.6)
        )

        self._true_humidity = max(
            20.0,
            min(85.0, self._true_humidity),
        )

    def read(self):

        timestamp = time.time()

        # Missing reading
        if random.random() < 0.008:

            return Reading(
                value=None,
                unit="%",
                timestamp=timestamp,
                quality="missing",
                error="TIMEOUT",
            )

        self._drift_true_value()

        noisy_value = (
            self._true_humidity
            + random.uniform(-2.0, 2.0)
        )

        calibrated = (
            noisy_value
            + config.HUMIDITY_OFFSET_PCT
        )

        if not (
            config.HUMIDITY_MIN_PCT
            <= calibrated
            <= config.HUMIDITY_MAX_PCT
        ):

            return Reading(
                value=round(calibrated, 2),
                unit="%",
                timestamp=timestamp,
                quality="out_of_range",
                error="RANGE",
            )

        return Reading(
            value=round(calibrated, 2),
            unit="%",
            timestamp=timestamp,
            quality="ok",
        )