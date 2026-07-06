"""
demo.py
--------
EcoBuck Firmware Demonstration

This program simulates the complete firmware workflow:

Sensor
    ↓
Filtering
    ↓
State Machine
    ↓
JSON Payload

Run:

python demo.py
"""

import time

from sensors import (
    SimulatedTemperatureSensor,
    SimulatedHumiditySensor,
)

from filters import RollingFilter
from state_machine import CompostStateMachine
from payload import build_payload, to_json

import config


def print_header():

    print("\n")
    print("=" * 70)
    print("            EcoBuck Firmware Demonstration")
    print("=" * 70)
    print(f"Device ID : {config.DEVICE_ID}")
    print(f"Firmware  : {config.FIRMWARE_VERSION}")
    print("=" * 70)


def main():

    print_header()

    # Start compost in active (hot) phase
    temperature_sensor = SimulatedTemperatureSensor(start_temp_c=45)

    humidity_sensor = SimulatedHumiditySensor(
        start_humidity=55
    )

    temperature_filter = RollingFilter()

    state_machine = CompostStateMachine()

    reading_number = 1

    while True:

        print("\n")
        print("-" * 70)
        print(f"Reading #{reading_number}")
        print("-" * 70)

        # --------------------------------------------------
        # Read Sensors
        # --------------------------------------------------

        temp = temperature_sensor.read()

        humidity = humidity_sensor.read()

        # --------------------------------------------------
        # Filter Temperature
        # --------------------------------------------------

        filtered = temperature_filter.push(
            temp.value,
            temp.quality,
            temp.timestamp,
        )

        # --------------------------------------------------
        # Update Compost State
        # --------------------------------------------------

        state = state_machine.update(
            temp_c=filtered["filtered"],
            humidity_pct=humidity.value,
            quality_flag=filtered["quality"],
            is_stale=temperature_filter.is_stale(),
        )

        # --------------------------------------------------
        # Build JSON Payload
        # --------------------------------------------------

        payload = build_payload(
            temp_reading=temp,
            humidity_reading=humidity,
            filtered_temp=filtered["filtered"],
            trend_avg_temp=filtered["trend_avg"],
            state=state,
            quality_flag=filtered["quality"],
            cycle_age_days=state_machine.cycle_age_days(),
        )

        # --------------------------------------------------
        # Console Output
        # --------------------------------------------------

        print(f"Temperature Raw      : {temp.value}")
        print(f"Temperature Filtered : {filtered['filtered']}")
        print(f"Temperature Average  : {filtered['trend_avg']}")

        print()

        print(f"Humidity             : {humidity.value}")

        print()

        print(f"Quality Flag         : {filtered['quality']}")

        print(f"Outlier              : {filtered['is_outlier']}")

        print(f"State                : {state.value}")

        print()

        print("JSON Payload")

        print("=" * 70)

        print(to_json(payload))

        print("=" * 70)

        reading_number += 1

        time.sleep(config.READ_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()