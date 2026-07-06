"""
config.py
---------
Single source of truth for calibration constants, thresholds and
device identity. Keeping these in one file means Assignment A's
calibration updates never require touching sensor driver code.
"""

DEVICE_ID = "ecobuck-dev-001"
FIRMWARE_VERSION = "0.1.0"

# ------------------------------------------------------------------
# Calibration offsets
# ------------------------------------------------------------------
# These are placeholder values until Assignment A provides
# actual calibration values from the real sensors.

TEMP_OFFSET_C = -0.5
HUMIDITY_OFFSET_PCT = 2.0

# ------------------------------------------------------------------
# Valid Sensor Ranges
# ------------------------------------------------------------------

TEMP_MIN_C = -10.0
TEMP_MAX_C = 90.0

HUMIDITY_MIN_PCT = 0.0
HUMIDITY_MAX_PCT = 100.0

# ------------------------------------------------------------------
# Filtering Configuration
# ------------------------------------------------------------------

# Number of values used in median filter
MEDIAN_WINDOW = 5

# Number of values used for rolling average
MOVING_AVG_WINDOW = 10

# Maximum allowed jump between consecutive readings
# before considering it an outlier.
OUTLIER_MAX_JUMP_C = 8.0

# Reading becomes stale after this many seconds.
STALE_AFTER_SECONDS = 900      # 15 minutes

# ------------------------------------------------------------------
# Compost State Machine Thresholds
# ------------------------------------------------------------------

# Assumed surrounding temperature
AMBIENT_TEMP_C = 25.0

# Temperature must be within ±3°C of ambient
# before compost can be considered stable.
READY_TEMP_DELTA_C = 3.0

# Acceptable humidity range
READY_HUMIDITY_MIN = 40.0
READY_HUMIDITY_MAX = 60.0

# Compost must remain stable this long
READY_CANDIDATE_STABLE_DAYS = 2.5

# Never declare ready before this age
MIN_CYCLE_AGE_DAYS = 14

# Compost considered actively decomposing if
# temperature exceeds ambient by this amount.
ACTIVE_COMPOSTING_TEMP_DELTA_C = 10.0

# ------------------------------------------------------------------
# Reading Cycle
# ------------------------------------------------------------------

# Bench-test reading interval
READ_INTERVAL_SECONDS = 30

# Backend summary interval
SUMMARY_INTERVAL_SECONDS = 300