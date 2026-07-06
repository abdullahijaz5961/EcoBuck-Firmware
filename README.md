# EcoBuck Firmware & Logic

Firmware simulation for the EcoBuck Smart Compost Monitoring System.

This project simulates an IoT firmware layer responsible for reading compost sensor data, cleaning noisy readings, classifying compost status, and packaging data for a backend.

---

## Features

- Simulated Temperature Sensor
- Simulated Humidity Sensor
- Calibration Offsets
- Quality Flags
- Median Filter
- Rolling Average Filter
- Outlier Detection
- Stale Data Detection
- Compost State Machine
- JSON Payload Generation
- Unit Tests

---

## Project Structure

```
EcoBuck-Firmware/
│
├── config.py
├── sensors.py
├── filters.py
├── state_machine.py
├── payload.py
├── demo.py
│
├── tests/
│   └── test_state_machine.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation

Clone the repository.

```bash
git clone https://github.com/YOUR_USERNAME/EcoBuck-Firmware.git
```

Move into the project.

```bash
cd EcoBuck-Firmware
```

Create virtual environment.

Windows

```bash
python -m venv venv
```

Activate it.

```bash
venv\Scripts\activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

---

## Run Demo

```bash
python demo.py
```

---

## Run Tests

```bash
pytest
```

or

```bash
python -m pytest tests/
```

---

## Workflow

```
Temperature Sensor
        │
        ▼
Rolling Filter
        │
        ▼
State Machine
        │
        ▼
JSON Payload
        │
        ▼
Backend
```

---

## Compost States

- Boot
- Active Composting
- Cooling / Stabilizing
- Ready Candidate
- Ready Confirmed
- Needs Attention

---

## Payload Example

```json
{
    "device_id": "ecobuck-dev-001",
    "firmware_version": "0.1.0",
    "status": "active_composting"
}
```

---

## Author

Ali

EcoBuck Internship Project

2026