# SAMEER — M300 Modulator Control GUI

A PyQt5 desktop interface for monitoring and controlling the **M300 Modulator**, supporting both **offline simulation** and **Modbus TCP** communication (`pymodbus`).

## Features

- **Main Page**: Structured 2×3 layout for **CCPS** (voltage set/read, power read), **Filament** (set, voltage/current read), **Modulator status** (system real time, control system uptime, remaining time), **Switch** (PRF and pulse width set/read), **Modbus status** (connection state and registers `5532`, `5534`, `5536`), and **System state**.
- **Interlocks**: Live LED status and word-wrapped bit descriptions across **Standby**, **HV**, and **Trig** interlocks, plus a header **Interlock summary** and **Reset** button.
- **Test (Simulation)**: Bit-level interlock activation/clearing, simulated modulator readback overrides, and `< 24 V` / `>= 24 V` water supply simulation.
- **Additional Tabs** (`secondary_tabs.py`):
  - **Parameters**: Operating limits & protection settings and Modbus/timing configuration.
  - **Calibrate**: Gain (scale) and offset calibration per channel.
  - **Login**: Role-based session login (`Operator`, `Engineer`, `Administrator`).
  - **Update firmware**: Firmware version info, package selector (`.bin` / `.hex`), and simulated upload progress.
  - **Self test**: Automated checks for link status, interlock registers (`5532`, `5534`, `5536`), water supply, and readback sanity.
  - **Event Log**: Full-page log viewer with live filtering and `.txt` export, synced with the draggable bottom Event Log panel.
  - **Quick Find**: Instant search across tabs, Modbus registers, and interlock bits (double-click to jump to a tab).
- **Dockable Digitizer Window**: Right-hand panel with horizontal drag-resizing and a **Pop Out / Dock Back** window toggle, ready for Manifold Port 1–8 integration.

## Project Structure

| File | Description |
| :--- | :--- |
| `main_updated.py` | Main PyQt5 GUI running in simulation mode (`ScandiNovaSimulator`). |
| `main_real_modbus (2).py` | PyQt5 GUI wired to `ScandiNovaModbus` (`172.17.3.5:502`) with read-only hardware safety guards. |
| `sameer_theme.py` | SAMEER stylesheet, logo loader (`sameer_logo.png`), tab configuration, and `DigitizerPanel`. |
| `secondary_tabs.py` | Implementations for Parameters, Calibrate, Login, Update firmware, Self test, Event Log, and Quick Find tabs. |
| `interlocks.py` | Bit definitions and Modbus register addresses (`5532`, `5534`, `5536`) for Standby, HV, and Trig interlocks. |
| `scandinova_simulator_updated.py` | In-memory simulator backend for registers, setpoints, and readbacks. |
| `scandinova_modbus.py` | Modbus TCP client wrapper using `pymodbus`. |
| `scandinova_modbus_real.py` | Extended Modbus TCP client for live M0300 readbacks. |
| `testscandinova.py` | CLI diagnostic script to test Modbus TCP connectivity and print interlock bit states. |
| `sameer_logo.png` | SAMEER logo asset used in the GUI header and window icon. |

## Prerequisites & Installation

Requires **Python 3.10+** and the following packages:

```bash
pip install PyQt5 pymodbus
```

## Usage

### 1. Run Simulation GUI
```bash
python main_updated.py
```

### 2. Run Real Modbus GUI
Targets Modbus TCP `172.17.3.5:502`:
```bash
python "main_real_modbus.py"
```

### 3. Run Modbus CLI Connection Test
```bash
python testscandinova.py
```

## Default Login Credentials (Login Tab)

| Role | Username | Password |
| :--- | :--- | :--- |
| Operator | `operator` | `operator` |
| Engineer | `engineer` | `sameer` |
| Administrator | `admin` | `admin` |
