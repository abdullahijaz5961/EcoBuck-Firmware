"""
state_machine.py
----------------
Converts cleaned sensor readings into compost status.

State Flow

BOOT
   ↓
ACTIVE_COMPOSTING
   ↓
COOLING_STABILIZING
   ↓
READY_CANDIDATE
   ↓
READY_CONFIRMED

At any time:

Sensor Error
Missing Data
Too Dry
Too Wet
Extreme Temperature

↓

NEEDS_ATTENTION
"""

import time
from enum import Enum

import config


class CompostState(str, Enum):

    BOOT = "boot_self_test"

    NOT_READY = "not_ready"

    ACTIVE_COMPOSTING = "active_composting"

    COOLING_STABILIZING = "cooling_stabilizing"

    READY_CANDIDATE = "ready_candidate"

    READY_CONFIRMED = "ready_confirmed"

    NEEDS_ATTENTION = "needs_attention"


class CompostStateMachine:

    def __init__(self, cycle_start_time=None):

        self.state = CompostState.BOOT

        self.cycle_start_time = (
            cycle_start_time or time.time()
        )

        self._stable_since = None

        self._last_now = self.cycle_start_time

        self.manual_validation = False

    def cycle_age_days(self, now=None):

        if now is None:
            now = self._last_now

        return (
            now - self.cycle_start_time
        ) / 86400

    def validate_sample(self):
        """
        Human confirms compost is ready.
        """

        self.manual_validation = True

    def update(
        self,
        temp_c,
        humidity_pct,
        quality_flag,
        is_stale,
        now=None,
    ):

        if now is None:
            now = time.time()

        self._last_now = now

        # -------------------------------------------------
        # Sensor Problems
        # -------------------------------------------------

        if (
            is_stale
            or quality_flag in (
                "sensor_error",
                "missing",
                "out_of_range",
            )
        ):

            self.state = CompostState.NEEDS_ATTENTION
            self._stable_since = None

            return self.state

        if temp_c is None or humidity_pct is None:

            self.state = CompostState.NEEDS_ATTENTION
            self._stable_since = None

            return self.state

        # -------------------------------------------------
        # Environmental Problems
        # -------------------------------------------------

        if humidity_pct < 20:

            self.state = CompostState.NEEDS_ATTENTION
            self._stable_since = None

            return self.state

        if humidity_pct > 75:

            self.state = CompostState.NEEDS_ATTENTION
            self._stable_since = None

            return self.state

        if (
            temp_c
            > config.AMBIENT_TEMP_C + 40
        ):

            self.state = CompostState.NEEDS_ATTENTION
            self._stable_since = None

            return self.state

        # -------------------------------------------------
        # Active Composting
        # -------------------------------------------------

        temp_difference = (
            temp_c - config.AMBIENT_TEMP_C
        )

        if (
            temp_difference
            >= config.ACTIVE_COMPOSTING_TEMP_DELTA_C
        ):

            self.state = (
                CompostState.ACTIVE_COMPOSTING
            )

            self._stable_since = None

            return self.state

        # -------------------------------------------------
        # Cooling Phase
        # -------------------------------------------------

        near_ambient = (
            abs(temp_difference)
            <= config.READY_TEMP_DELTA_C
        )

        humidity_ok = (
            config.READY_HUMIDITY_MIN
            <= humidity_pct
            <= config.READY_HUMIDITY_MAX
        )

        if not near_ambient:

            self.state = (
                CompostState.COOLING_STABILIZING
            )

            self._stable_since = None

            return self.state

        # -------------------------------------------------
        # Stable Conditions
        # -------------------------------------------------

        if near_ambient and humidity_ok:

            if self._stable_since is None:

                self._stable_since = now

            stable_days = (
                now - self._stable_since
            ) / 86400

        else:

            self._stable_since = None

            stable_days = 0

        old_enough = (
            self.cycle_age_days(now)
            >= config.MIN_CYCLE_AGE_DAYS
        )

        stable_long_enough = (
            stable_days
            >= config.READY_CANDIDATE_STABLE_DAYS
        )

        # -------------------------------------------------
        # Ready Decision
        # -------------------------------------------------

        if (
            near_ambient
            and humidity_ok
            and old_enough
            and stable_long_enough
        ):

            if self.manual_validation:

                self.state = (
                    CompostState.READY_CONFIRMED
                )

            else:

                self.state = (
                    CompostState.READY_CANDIDATE
                )

        else:

            self.state = (
                CompostState.COOLING_STABILIZING
            )

        return self.state