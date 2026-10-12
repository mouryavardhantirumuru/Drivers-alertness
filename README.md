# 🚗 Driver Alertness & Fatigue Monitoring System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.13.0-green?logo=opencv)
![Pygame](https://img.shields.io/badge/Pygame-2.5.7-red?logo=pygame)
![License](https://img.shields.io/badge/License-Academic-lightgrey)

A real-time, non-intrusive **Computer Vision and AI Mini-Project** designed to detect driver drowsiness, microsleeps, frequent head nodding, and prolonged yawning using OpenCV Haar Cascades, temporal tracking algorithms, and a multi-tier audio alarm system.

---

## 🌟 Key Features

* **Real-Time Temporal Eye Closure Detection**: Distinguishes normal blinks ($100-300\text{ ms}$) from dangerous microsleeps ($\ge 2.0\text{ seconds}$).
* **Vertical Head Nod Tracking ($\Delta Y$)**: Tracks sudden downward head slumps using vertical centroid tracking ($> 15\text{ px}$ displacement) across a 10-second sliding temporal memory window.
* **Yawn & Oral Cavity Fatigue Detection**: Analyzes lower-face oral cavity ratio to flag continuous yawning episodes ($> 2.5\text{ seconds}$).
* **Cockpit Heads-Up Display (HUD)**: Glassmorphic dashboard featuring:
  * Dynamic Alertness Score ($0 - 100\%$)
  * Real-time Eye Closure Chronometer progress bar
  * Head Nod Counter ($X / 3$)
  * Critical red flashing border alert
  * Real-time FPS telemetry
* **Dual-Layer Fail-Safe Audio Alarm**:
  * **Tier 1**: Pygame Mixer infinite-loop siren sound
  * **Tier 2**: Windows kernel `winsound` asynchronous daemon thread fail-safe
  * Auto-synthesizes an emergency siren `.wav` if external files are missing
* **Persistent Event CSV Logger**: Automatically logs drowsiness incidents with timestamps into `results/drowsiness_log.csv`.
* **Complete PowerPoint Presentation Deck**: Auto-generates a 16-slide professional 16:9 widescreen presentation deck (`Driver_Alertness_Monitoring_Presentation.pptx`).

---

## 📁 Project Architecture

```
driver-alertness-monitoring/
│
├── main.py                        # Primary application entry point
├── run.bat                        # 1-Click Windows launch script
├── requirements.txt               # Dependencies list
├── README.md                      # Complete project documentation
├── PROJECT_REPORT.md              # University academic project report
├── generate_presentation.py       # 16-Slide PowerPoint deck generator
├── generate_demo_assets.py        # Demo screenshot synthesis utility
│
├── src/                           # Core source modules
│   ├── __init__.py
│   ├── detector.py                # Face, eye, head nod & fatigue logic
│   ├── audio_manager.py           # Pygame mixer & winsound alarm engine
│   ├── ui_overlay.py              # Heads-Up Display (HUD) renderer
│   └── logger.py                  # CSV event logger
│
├── assets/                        # Audio assets & emergency siren wav
│   └── alarm.wav
│
├── screenshots/                   # Generated HUD visual artifacts
│   ├── hud_alert_state.png
│   ├── hud_warning_nodding.png
│   └── hud_critical_drowsy.png
│
└── results/                       # Incident logs & session metrics
    └── drowsiness_log.csv
```

---

## ⚡ Quick Start Guide

### 1. Prerequisites
Ensure Python 3.10 or higher is installed on your system.

Install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Run the Application

#### Option A: 1-Click Launcher (Windows)
Simply double-click `run.bat` in File Explorer.

#### Option B: Terminal Command
```bash
# Standard webcam monitoring (Camera Index 0)
python main.py

# Specify custom webcam index or thresholds
python main.py --camera 1 --eye-time 2.5 --nod-max 3

# Demo / Simulation Mode (Test without webcam hardware attached)
python main.py --demo
```

---

## ⌨️ Interactive Controls (In-Camera Window)

| Key | Action |
|:---:|---|
| **`Q`** or **`ESC`** | Safely quit the application and release camera |
| **`R`** | Reset active session counters (nods, timers, alert states) |
| **`M`** | Toggle audio alarm siren (Mute / Unmute) |
| **`S`** | Capture high-resolution timestamped snapshot into `screenshots/` |

---

## 📊 Command-Line Arguments

| Flag | Default | Description |
|---|---|---|
| `--camera` | `0` | Camera device index (`0`, `1`, etc.) |
| `--eye-time` | `2.0` | Seconds eyes must stay closed to trigger critical alarm |
| `--nod-thresh`| `15` | Pixel displacement threshold for head downward slump |
| `--nod-max` | `3` | Max nods within 10-second window before declaring drowsiness |
| `--demo` | `False` | Run simulated cockpit video feed without physical camera |

---

## 🖥️ Generating Presentation Slides

To regenerate the professional 16:9 PowerPoint presentation deck:
```bash
python generate_presentation.py
```
This produces `Driver_Alertness_Monitoring_Presentation.pptx` complete with architecture diagrams, formulas, embedded HUD screenshots, benchmark tables, and viva-voce questions.

---

## 🎓 Viva-Voce Questions & Quick Answers

1. **Why use OpenCV Haar Cascades instead of deep neural networks?**
   > Haar Cascades execute in $< 20\text{ ms}$ on edge CPUs without GPUs, ensuring real-time $30\text{ FPS}$ performance with minimal latency and ultra-low power consumption.
2. **How does the system prevent false alarms from natural blinking?**
   > Normal blinks last $100-300\text{ ms}$. Our temporal accumulator requires eyes to remain closed continuously for $\ge 2.0\text{ seconds}$ before sounding an alarm.
3. **How does the head nod detection work?**
   > It computes vertical facial displacement $\Delta Y = C_y(t) - C_y(t-1)$. Sudden downward tilts $> 15\text{ px}$ with a $0.4\text{s}$ debounce cooldown increment a 10-second sliding memory window.
4. **What fail-safes exist for audio alerts?**
   > If the primary sound file or Pygame SDL audio driver is unavailable, the system automatically synthesizes a local siren `.wav` and triggers Windows kernel `winsound` daemon threads.

---

## 📄 License & Credits
Developed as an Academic Mini-Project for Computer Vision, Embedded Systems, and Real-Time Artificial Intelligence.
