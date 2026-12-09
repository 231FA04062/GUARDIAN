import streamlit as st
from datetime import datetime
from .config import PROFILES

def baseline(system):
    p = PROFILES[system]
    return {
        "temperature": float(p["normal"]), "rpm": float(p["rpm"]),
        "pressure": float(p["pressure"]), "vibration": float(p["vibration"]),
        "cpu": 34.0, "ram": 48.0, "fan": 2400.0, "network": 110.0,
        "power": 250.0, "flow": 420.0, "power_output": 250.0,
    }

def init_state():
    defaults = {
        "selected_system": "Centrifuge Array", "mode": "IDLE", "tick": 0,
        "status": "NORMAL", "score": 0, "telemetry": baseline("Centrifuge Array"),
        "history": [], "alerts": [], "reports": [], "last_signature": "",
        "scenario_id": 0, "scenario_started": None, "scenario_reported": False,
        "theme": "Light", "notifications_enabled": True,
        "email_enabled": False, "sms_enabled": False, "recipient_email": "",
        "recipient_phone": "", "smtp_host": "smtp.gmail.com", "smtp_port": 587,
        "smtp_user": "", "smtp_password": "", "twilio_sid": "",
        "twilio_token": "", "twilio_from": "", "warning_threshold": 40.0,
        "rpm_sensitivity": 15.0, "pressure_sensitivity": 30.0,
        "vibration_sensitivity": 2.0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def reset_system(system):
    s = st.session_state
    s.selected_system = system
    s.telemetry = baseline(system)
    s.mode, s.tick, s.status, s.score = "IDLE", 0, "NORMAL", 0
    s.history, s.last_signature = [], ""
    s.warning_threshold = float(PROFILES[system]["warning"])

def today_items(items, key):
    today = datetime.now().strftime("%Y-%m-%d")
    return [x for x in items if str(x.get(key, "")).startswith(today)]
