"""
payload.py
----------
Packages device readings into a JSON payload that can be sent
to the backend.

This module keeps the payload format separate from the sensor
and state-machine logic so future schema changes are easy.
"""

import json
import time

import config


def build_payload(
    temp_reading,
    humidity_reading,
    filtered_temp,
    trend_avg_temp,
    state,
    quality_flag,
    cycle_age_days,
    battery_pct=None,
):
    """
    Build a Python dictionary representing one device payload.
    """

    payload = {

        "device_id": config.DEVICE_ID,

        "firmware_version": config.FIRMWARE_VERSION,

        "schema_version": 1,

        "timestamp": int(time.time()),

        "readings": {

            "temperature_c": {

                "raw": temp_reading.value,

                "filtered": filtered_temp,

                "trend_avg": trend_avg_temp,

                "quality": temp_reading.quality,

                "error": temp_reading.error,
            },

            "humidity_pct": {

                "raw": humidity_reading.value,

                "quality": humidity_reading.quality,

                "error": humidity_reading.error,
            },
        },

        "status": state.value,

        "quality_flag": quality_flag,

        "cycle_age_days": round(cycle_age_days, 2),

        "battery_pct": battery_pct,
    }

    return payload


def to_json(payload):
    """
    Convert payload dictionary into formatted JSON.
    """

    return json.dumps(
        payload,
        indent=4,
    )