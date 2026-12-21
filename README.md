# Aviation Airspace Kinematics, Flight Gradient & 1090 MHz Channel Occupancy

An aviation telemetry analytics and flight-dynamics toolkit built in **Python & NumPy** that transforms decoded Mode-S / ADS-B squitter streams into aerodynamic performance and airspace sector metrics.

## New Analytical Metrics
* **Specific Energy Altitude ($H_e = h + V^2 / 2g$):** Quantifies total mechanical energy state and kinetic energy altitude bonus across cruising and maneuvering aircraft (`3,325 ft` to `39,000 ft`).
* **Climb / Descent Gradient (`ft/NM`):** Computes true aerodynamic climb and approach slopes (`-445.3 ft/NM` steep descent to `+710.8 ft/NM` initial climb) independent of wind-induced ground-speed changes.
* **Airspace Quadrant & Heading Polar Rose:** Maps traffic flow corridors across the London TMA (`North-West`, `South-West`, `North-East`, `South-East` sectors).
* **Mode-S Squitter Rate & CRC Efficiency:** Audits per-aircraft transmit cadence (`packets/min`) and exact vs. 1-bit error-corrected frame recovery ratios across **404 packets**.

## Airspace Kinematics & Energy Dashboard
![Airspace Kinematics Dashboard](reports/airspace_kinematics_dashboard.png)

## Repository Structure
* `scripts/airspace_kinematics_analyzer.py` — Computes specific energy altitude, climb/descent gradients (`ft/NM`), sector quadrants, and polar traffic plots.
* `reports/airspace_kinematics_report.csv` — Full 31-aircraft kinematic and squitter-rate telemetry dataset.
* `reports/airspace_kinematics_dashboard.png` — 4-panel polar heading rose, airspace quadrant, flight gradient, and kinetic energy dashboard.

---

## Author & License

- **Author:** Shahnawaz Khurram — Principal RF & DSP Engineer
- **Organization:** [Signal Research Lab](https://github.com/signalresearchlab-dotcom)
- **License:** MIT License (`Copyright (c) 2026 Shahnawaz Khurram — Signal Research Lab`)

## Consulting, Custom R&D & Collaboration

![Signal Research Lab — Consulting & Collaboration](https://raw.githubusercontent.com/signalresearchlab-dotcom/aviation-traffic-kinematics-analyzer/main/SIGNAL_RESEARCH_LAB_SERVICES.png)
