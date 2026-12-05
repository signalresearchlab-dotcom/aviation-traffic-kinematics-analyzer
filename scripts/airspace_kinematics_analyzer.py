#!/usr/bin/env python3
"""
Airspace Traffic Kinematics, Energy Altitude & 1090 MHz Channel Occupancy Analyzer
Computes Specific Energy Altitude, Climb/Descent Gradient (ft/NM),
Corridor Sector Distribution, and Mode-S Squitter Duty Cycle.
"""
from __future__ import annotations
import csv, json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main() -> int:
    rep_dir = Path("/home/lts/Desktop/adsb/out_adsb/08_final_adsb_report")
    all_data = json.loads((rep_dir / "adsb_all_frames.json").read_text(encoding="utf-8"))
    rf_map = {r["icao"]: r for r in csv.DictReader((rep_dir / "adsb_rf_fingerprinting_forensics.csv").open(encoding="utf-8"))}

    rows = []
    for ac in all_data["aircraft"]:
        icao = ac["icao"]
        rf = rf_map.get(icao, {})
        tot_fr = ac["exact_frames"] + ac["corrected_frames"]
        dur_s = max(ac["last_seen_s"] - ac["first_seen_s"], 1.0)
        rate_pm = round((tot_fr / dur_s) * 60.0, 2) if tot_fr > 1 else None
        crc_clean_pct = round(100.0 * ac["exact_frames"] / max(tot_fr, 1), 1)

        alt_ft = ac.get("altitude_ft")
        spd_kt = ac.get("speed_kt")
        hdg = ac.get("heading_deg")
        vr_str = rf.get("vertical_rate_fpm", "")
        vr_fpm = float(vr_str) if vr_str != "" else None

        # Specific Energy Altitude: He = h + V^2 / (2g) in feet
        energy_alt_ft = None
        if alt_ft is not None and spd_kt is not None:
            v_fps = spd_kt * 1.68781
            energy_alt_ft = int(round(alt_ft + (v_fps ** 2) / (2.0 * 32.174)))

        # Climb/Descent Gradient in ft per Nautical Mile
        grad_ft_nm = None
        if vr_fpm is not None and spd_kt and spd_kt > 50:
            grad_ft_nm = round((vr_fpm * 60.0) / spd_kt, 1)

        # Airspace Quadrant relative to Heathrow (51.4700, -0.4543)
        lat, lon = ac.get("last_lat"), ac.get("last_lon")
        if lat is not None and lon is not None:
            ns = "North" if lat >= 51.47 else "South"
            ew = "East" if lon >= -0.4543 else "West"
            sector = f"{ns}-{ew}"
        else:
            sector = "Unresolved"

        rows.append({
            "icao": icao,
            "callsign": ac.get("callsign") or "",
            "sector": sector,
            "total_frames": tot_fr,
            "crc_exact_pct": crc_clean_pct,
            "squitter_rate_per_min": rate_pm if rate_pm is not None else "",
            "baro_alt_ft": alt_ft if alt_ft is not None else "",
            "energy_alt_ft": energy_alt_ft if energy_alt_ft is not None else "",
            "ground_speed_kt": spd_kt if spd_kt is not None else "",
            "heading_deg": hdg if hdg is not None else "",
            "vertical_rate_fpm": int(vr_fpm) if vr_fpm is not None else "",
            "gradient_ft_per_nm": grad_ft_nm if grad_ft_nm is not None else "",
        })

    out_csv = Path("reports/airspace_kinematics_report.csv")
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # 4-Panel Airspace Kinematics & Channel Occupancy Plot
    fig = plt.figure(figsize=(13, 9.2), facecolor="#0b1320")

    # 1. Polar Heading Rose
    ax1 = fig.add_subplot(2, 2, 1, projection="polar", facecolor="#111c2e")
    hdgs = [math.radians(r["heading_deg"]) for r in rows if r["heading_deg"] != ""]
    spds = [r["ground_speed_kt"] for r in rows if r["heading_deg"] != "" and r["ground_speed_kt"] != ""]
    ax1.scatter(hdgs, spds, color="#38bdf8", s=55, alpha=0.9)
    ax1.set_theta_zero_location("N")
    ax1.set_theta_direction(-1)
    ax1.tick_params(colors="#94a3b8")
    ax1.grid(True, color="#64748b", alpha=0.3)
    ax1.set_title("1. Airspace Heading & Ground Speed Polar Rose (kt)", color="white", fontsize=10.5, pad=14)

    # 2. Sector Traffic Distribution
    ax2 = fig.add_subplot(2, 2, 2, facecolor="#111c2e")
    sec_counts = {}
    for r in rows:
        sec_counts[r["sector"]] = sec_counts.get(r["sector"], 0) + 1
    secs = list(sec_counts.keys())
    ax2.bar(secs, [sec_counts[s] for s in secs], color=["#10b981", "#38bdf8", "#f59e0b", "#f43f5e", "#64748b"][:len(secs)])
    ax2.tick_params(colors="#94a3b8")
    ax2.grid(True, axis="y", linestyle="--", alpha=0.25, color="#64748b")
    ax2.set_title("2. Aircraft Count by London TMA Airspace Quadrant", color="white", fontsize=10.5)
    ax2.set_ylabel("Unique Aircraft", color="#94a3b8")

    # 3. Climb / Descent Gradient (ft/NM)
    ax3 = fig.add_subplot(2, 2, 3, facecolor="#111c2e")
    g_rows = [r for r in rows if r["gradient_ft_per_nm"] != "" and r["gradient_ft_per_nm"] != 0]
    g_rows.sort(key=lambda x: x["gradient_ft_per_nm"])
    labels = [r["callsign"] or r["icao"] for r in g_rows]
    grads = [r["gradient_ft_per_nm"] for r in g_rows]
    colors = ["#f43f5e" if g < 0 else "#10b981" for g in grads]
    ax3.barh(labels, grads, color=colors)
    ax3.axvline(0, color="white", lw=0.8)
    ax3.tick_params(colors="#94a3b8")
    ax3.grid(True, axis="x", linestyle="--", alpha=0.25, color="#64748b")
    ax3.set_title("3. Flight Path Climb / Descent Gradient (ft / Nautical Mile)", color="white", fontsize=10.5)
    ax3.set_xlabel("Gradient (ft/NM) [Red = Descent, Green = Climb]", color="#94a3b8")

    # 4. Specific Energy Altitude vs Barometric Altitude
    ax4 = fig.add_subplot(2, 2, 4, facecolor="#111c2e")
    e_rows = [r for r in rows if r["baro_alt_ft"] != "" and r["energy_alt_ft"] != ""]
    baro = [r["baro_alt_ft"] for r in e_rows]
    kin_bonus = [r["energy_alt_ft"] - r["baro_alt_ft"] for r in e_rows]
    ax4.scatter(baro, kin_bonus, color="#facc15", s=55)
    for r in e_rows:
        if r["callsign"]:
            ax4.annotate(r["callsign"], (r["baro_alt_ft"], r["energy_alt_ft"] - r["baro_alt_ft"]), color="#e2e8f0", fontsize=8)
    ax4.tick_params(colors="#94a3b8")
    ax4.grid(True, linestyle="--", alpha=0.25, color="#64748b")
    ax4.set_title("4. Kinetic Energy Altitude Bonus V²/(2g) vs. Altitude", color="white", fontsize=10.5)
    ax4.set_xlabel("Barometric Altitude (ft)", color="#94a3b8")
    ax4.set_ylabel("Kinetic Energy Bonus (ft)", color="#94a3b8")

    fig.suptitle("Aviation Airspace Kinematics, Flight Gradient & Energy Profiling (1090 MHz ADS-B)", color="white", fontsize=13, fontweight="bold")
    fig.tight_layout()
    out_png = Path("reports/airspace_kinematics_dashboard.png")
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Generated Kinematics CSV -> {out_csv} & Dashboard -> {out_png}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
