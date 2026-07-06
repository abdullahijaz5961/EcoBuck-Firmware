"""
Unit tests for the compost state machine and filtering logic.

Run:

python -m pytest tests/

or simply

pytest
"""

import sys
import os
import time
import unittest

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..")
)

from state_machine import (
    CompostStateMachine,
    CompostState,
)

from filters import RollingFilter

import config


class TestStateMachine(unittest.TestCase):

    def setUp(self):

        self.t0 = time.time()

        self.fsm = CompostStateMachine(
            cycle_start_time=self.t0
        )

    def test_sensor_error_forces_needs_attention(self):

        state = self.fsm.update(
            temp_c=25,
            humidity_pct=50,
            quality_flag="sensor_error",
            is_stale=False,
            now=self.t0,
        )

        self.assertEqual(
            state,
            CompostState.NEEDS_ATTENTION,
        )

    def test_missing_data_forces_needs_attention(self):

        state = self.fsm.update(
            temp_c=None,
            humidity_pct=None,
            quality_flag="missing",
            is_stale=False,
            now=self.t0,
        )

        self.assertEqual(
            state,
            CompostState.NEEDS_ATTENTION,
        )

    def test_hot_temp_is_active_composting(self):

        state = self.fsm.update(
            temp_c=45,
            humidity_pct=50,
            quality_flag="ok",
            is_stale=False,
            now=self.t0,
        )

        self.assertEqual(
            state,
            CompostState.ACTIVE_COMPOSTING,
        )

    def test_too_dry_is_needs_attention(self):

        state = self.fsm.update(
            temp_c=26,
            humidity_pct=10,
            quality_flag="ok",
            is_stale=False,
            now=self.t0,
        )

        self.assertEqual(
            state,
            CompostState.NEEDS_ATTENTION,
        )

    def test_too_wet_is_needs_attention(self):

        state = self.fsm.update(
            temp_c=26,
            humidity_pct=90,
            quality_flag="ok",
            is_stale=False,
            now=self.t0,
        )

        self.assertEqual(
            state,
            CompostState.NEEDS_ATTENTION,
        )

    def test_never_ready_from_one_sample(self):

        state = self.fsm.update(
            temp_c=25,
            humidity_pct=50,
            quality_flag="ok",
            is_stale=False,
            now=self.t0,
        )

        self.assertNotIn(
            state,
            (
                CompostState.READY_CANDIDATE,
                CompostState.READY_CONFIRMED,
            ),
        )

    def test_reaches_ready_candidate_after_sustained_stability(self):

        self.fsm.cycle_start_time = (
            self.t0
            - (config.MIN_CYCLE_AGE_DAYS + 1)
            * 86400
        )

        now = self.t0

        state = None

        steps = int(
            (
                config.READY_CANDIDATE_STABLE_DAYS
                * 86400
            )
            / 3600
        ) + 2

        for _ in range(steps):

            now += 3600

            state = self.fsm.update(
                temp_c=25.5,
                humidity_pct=50,
                quality_flag="ok",
                is_stale=False,
                now=now,
            )

        self.assertEqual(
            state,
            CompostState.READY_CANDIDATE,
        )

    def test_ready_confirmed_requires_manual_validation(self):

        self.fsm.cycle_start_time = (
            self.t0
            - (config.MIN_CYCLE_AGE_DAYS + 1)
            * 86400
        )

        self.fsm.validate_sample()

        now = self.t0

        state = None

        steps = int(
            (
                config.READY_CANDIDATE_STABLE_DAYS
                * 86400
            )
            / 3600
        ) + 2

        for _ in range(steps):

            now += 3600

            state = self.fsm.update(
                temp_c=25.5,
                humidity_pct=50,
                quality_flag="ok",
                is_stale=False,
                now=now,
            )

        self.assertEqual(
            state,
            CompostState.READY_CONFIRMED,
        )

    def test_interruption_resets_stability_timer(self):

        self.fsm.cycle_start_time = (
            self.t0
            - (config.MIN_CYCLE_AGE_DAYS + 1)
            * 86400
        )

        now = self.t0

        for _ in range(20):

            now += 3600

            self.fsm.update(
                temp_c=25.5,
                humidity_pct=50,
                quality_flag="ok",
                is_stale=False,
                now=now,
            )

        now += 3600

        self.fsm.update(
            temp_c=None,
            humidity_pct=None,
            quality_flag="missing",
            is_stale=False,
            now=now,
        )

        now += 3600

        state = self.fsm.update(
            temp_c=25.5,
            humidity_pct=50,
            quality_flag="ok",
            is_stale=False,
            now=now,
        )

        self.assertNotIn(
            state,
            (
                CompostState.READY_CANDIDATE,
                CompostState.READY_CONFIRMED,
            ),
        )


class TestRollingFilter(unittest.TestCase):

    def test_outlier_is_rejected(self):

        f = RollingFilter()

        t = time.time()

        for value in [
            25.0,
            25.2,
            24.8,
            25.1,
        ]:

            f.push(
                value,
                "ok",
                t,
            )

        before = f.current_median()

        result = f.push(
            80.0,
            "ok",
            t,
        )

        self.assertTrue(
            result["is_outlier"]
        )

        self.assertEqual(
            before,
            f.current_median(),
        )

    def test_missing_value_does_not_pollute_filter(self):

        f = RollingFilter()

        t = time.time()

        f.push(
            25,
            "ok",
            t,
        )

        f.push(
            None,
            "missing",
            t,
        )

        self.assertEqual(
            f.current_median(),
            25,
        )


if __name__ == "__main__":
    unittest.main()