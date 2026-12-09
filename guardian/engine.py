import math
import random
import streamlit as st
from datetime import datetime
from .config import PROFILES
from .state import baseline
from .notifications import deliver


def _level(value, warning, critical):
    """Convert a reading into a 0-100 anomaly severity."""
    value = float(value)
    warning = float(warning)
    critical = float(critical)
    if value <= warning:
        return 0.0
    if critical <= warning:
        return 100.0
    return min(100.0, max(0.0, (value-warning)/(critical-warning)*100))


def parameter_analysis():
    """Calculate anomaly severity for every applicable sensor."""
    s = st.session_state
    p = PROFILES[s.selected_system]
    t = s.telemetry
    kind = p["kind"]
    results = []

    def add(name, value, unit, severity, explanation):
        results.append({
            "parameter": name,
            "value": round(float(value), 2),
            "unit": unit,
            "severity": round(float(severity), 1),
            "condition": explanation
        })

    # Temperature applies to every equipment profile.
    temp_warning = float(s.warning_threshold)
    temp_critical = float(p["critical"])
    temp_score = _level(t["temperature"], temp_warning, temp_critical)
    add("Temperature", t["temperature"], "?C", temp_score,
        "High temperature" if temp_score else "Normal")

    if kind == "datacenter":
        # Data-center server parameters.
        add("CPU Usage", t["cpu"], "%",
            _level(t["cpu"], 75, 95),
            "High CPU utilization" if t["cpu"] > 75 else "Normal")

        add("RAM Usage", t["ram"], "%",
            _level(t["ram"], 80, 95),
            "High memory utilization" if t["ram"] > 80 else "Normal")

        add("Fan Speed", t["fan"], "RPM",
            _level(t["fan"], 3200, 4500),
            "Abnormal fan speed" if t["fan"] > 3200 else "Normal")

        add("Network Traffic", t["network"], "Mbps",
            _level(t["network"], 200, 450),
            "Unusual network traffic" if t["network"] > 200 else "Normal")

        add("Power Consumption", t["power"], "W",
            _level(t["power"], 350, 460),
            "High power consumption" if t["power"] > 350 else "Normal")

    else:
        # Rotating industrial equipment parameters.
        if p["rpm"] > 0:
            rpm_deviation = abs(t["rpm"] - p["rpm"]) / p["rpm"] * 100
            rpm_score = _level(rpm_deviation, 10, 40)
            add("RPM", t["rpm"], "RPM", rpm_score,
                "Abnormal rotational speed" if rpm_score else "Normal")

        pressure_deviation = (
            abs(t["pressure"] - p["pressure"])
            / max(abs(p["pressure"]), 0.1) * 100
        )
        pressure_score = _level(pressure_deviation, 20, 70)
        add("Pressure", t["pressure"], "bar", pressure_score,
            "Pressure deviation" if pressure_score else "Normal")

        vibration_increase = max(0, t["vibration"] - p["vibration"])
        vibration_score = _level(vibration_increase, 5, 25)
        add("Vibration", t["vibration"], "mm/s", vibration_score,
            "Excessive vibration" if vibration_score else "Normal")

        flow_deviation = abs(t["flow"] - 420) / 420 * 100
        flow_score = _level(flow_deviation, 15, 40)
        add("Flow Rate", t["flow"], "L/min", flow_score,
            "Abnormal flow rate" if flow_score else "Normal")

        output_deviation = abs(t["power_output"] - 250) / 250 * 100
        output_score = _level(output_deviation, 12, 35)
        add("Power Output", t["power_output"], "kW", output_score,
            "Power output deviation" if output_score else "Normal")

        add("Network Traffic", t["network"], "Mbps",
            _level(t["network"], 200, 450),
            "Unusual network traffic" if t["network"] > 200 else "Normal")

        add("Power Consumption", t["power"], "W",
            _level(t["power"], 350, 470),
            "High power consumption" if t["power"] > 350 else "Normal")

    return results


def score_readings():
    """Combined score using all applicable sensor readings."""
    results = parameter_analysis()
    if not results:
        return 0
    values = [x["severity"] for x in results]
    average = sum(values) / len(values)
    peak = max(values)
    combined = 0.65 * average + 0.35 * peak
    return int(round(min(100, combined)))


def make_report(reason):
    s = st.session_state
    report = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "system": s.selected_system,
        "scenario": s.mode,
        "status": s.status,
        "score": int(s.score),
        "temperature": round(s.telemetry["temperature"], 1),
        "reason": reason,
        "ticks": int(s.tick),
        "telemetry": dict(s.telemetry),
        "parameter_analysis": parameter_analysis(),
    }
    s.reports.insert(0, report)
    s.reports = s.reports[:100]
    s.scenario_reported = True
    return report


def create_alert(severity, message):
    s = st.session_state
    abnormal = [
        x for x in parameter_analysis()
        if x["severity"] >= 1
    ]
    alert = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "severity": severity,
        "system": s.selected_system,
        "status": s.status,
        "score": int(s.score),
        "temperature": round(s.telemetry["temperature"], 1),
        "message": message,
        "abnormal_parameters": abnormal,
        "delivery": "Pending",
    }
    alert["delivery"] = deliver(alert)
    s.alerts.insert(0, alert)
    s.alerts = s.alerts[:300]
    return alert


def start_scenario(mode):
    s = st.session_state
    s.mode, s.tick = mode, 0
    s.telemetry = baseline(s.selected_system)
    s.history, s.last_signature = [], ""
    s.status, s.score = "NORMAL", 0
    s.scenario_id += 1
    s.scenario_started = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    s.scenario_reported = False
    if mode == "ATTACK":
        create_alert("INFO", "Synthetic abnormal-telemetry scenario started.")
        make_report("Abnormal scenario started")


def stop_scenario():
    s = st.session_state
    if s.mode in ("ATTACK", "NORMAL") and not s.scenario_reported:
        make_report("Scenario stopped by user")
    s.mode = "STOPPED"


def evaluate():
    s = st.session_state
    analysis = parameter_analysis()
    s.score = score_readings()
    peak = max((x["severity"] for x in analysis), default=0)

    if peak >= 80 or s.score >= 65:
        s.status = "CRITICAL"
    elif peak >= 35 or s.score >= 25:
        s.status = "WARNING"
    else:
        s.status = "NORMAL"

    signature = f"{s.selected_system}:{s.status}"
    if s.status in ("WARNING", "CRITICAL") and signature != s.last_signature:
        abnormal_names = [
            x["parameter"] for x in analysis if x["severity"] >= 35
        ]
        description = (
            f"{s.status}: abnormal readings detected in "
            + ", ".join(abnormal_names)
        )
        create_alert(s.status, description)
        make_report(f"Automatic report: {description}")
        s.last_signature = signature
    elif s.status == "NORMAL":
        s.last_signature = ""


def advance_one_tick():
    s = st.session_state
    if s.mode not in ("NORMAL", "ATTACK"):
        return

    p, t = PROFILES[s.selected_system], s.telemetry
    s.tick += 1
    attack = s.mode == "ATTACK"
    ramp = min(1.0, s.tick / 12.0) if attack else 0.0

    if p["kind"] == "datacenter":
        t["temperature"] = p["normal"] + (
            17*ramp if attack else 0
        ) + random.uniform(-.35, .55)
        t["cpu"] = max(10, min(100, (91 if attack else 35) + random.uniform(-3, 3)))
        t["ram"] = max(10, min(100, (92 if attack else 48) + random.uniform(-2, 2)))
        t["fan"] = (4200 if attack else 2400) + random.uniform(-70, 70)
        t["network"] = (460 if attack else 110) + random.uniform(-12, 12)
        t["power"] = (440 if attack else 250) + random.uniform(-10, 10)
    else:
        t["temperature"] = p["normal"] + (
            (p["critical"]-p["normal"]+5)*ramp
            if attack else random.uniform(-.25, .25)
        )
        t["rpm"] = (
            p["rpm"] * (
                1 + (.40*math.sin(s.tick/1.8) if attack else 0)
                + random.uniform(-.008, .008)
            ) if p["rpm"] else 0
        )
        t["pressure"] = max(
            .1, p["pressure"] * (
                1 + (.65*math.sin(s.tick/2) if attack else 0)
                + random.uniform(-.015, .015)
            )
        )
        t["vibration"] = max(
            0, p["vibration"] + (25*ramp if attack else 0)
            + random.uniform(-.15, .15)
        )
        t["flow"] = max(
            0, 420*(1-.32*ramp if attack else 1) + random.uniform(-5, 5)
        )
        t["power_output"] = max(
            0, 250*(1-.22*ramp if attack else 1) + random.uniform(-4, 4)
        )
        t["network"] = (380 if attack else 110) + random.uniform(-10, 10)
        t["power"] = 250 + 110*ramp + random.uniform(-5, 5)

    evaluate()

    s.history.append({
        "time": datetime.now().strftime("%H:%M:%S"),
        "temperature": round(t["temperature"], 1),
        "score": s.score,
        "cpu": round(t["cpu"], 1),
        "ram": round(t["ram"], 1),
    })
    s.history = s.history[-90:]

    if attack and s.tick >= 24 and not s.scenario_reported:
        make_report("Abnormal scenario completed")
        s.mode = "COMPLETED"
