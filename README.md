# GUARDIAN — modular defensive monitoring demo

## Features
- Shared simulation state across Dashboard, Simulation & Detection, Live Monitoring and 3D Impact View.
- Abnormal scenario runs on a shared one-second clock, regardless of the selected workspace.
- Thermal impact colours update from the same temperature reading used by Live Monitoring.
- 3D model changes by monitored system. Touch zoom/rotation is disabled in the 3D panel.
- Automatic reports are created when an abnormal scenario starts and when warning/critical thresholds are detected.
- Dashboard KPIs, alert centre, CSV alert export and JSON report export.
- Light, Dark, Midnight Blue and Warm themes applied across the app.
- Optional email (SMTP) and SMS (Twilio) alert delivery.

## Run on Windows
Open PowerShell in this folder:

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\\Scripts\\Activate.ps1
```

## Run on macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Email / SMS
Configure credentials in Settings. For Gmail use an App Password. SMS uses Twilio and may incur charges. Credentials are kept in Streamlit session state for this demo; configure Streamlit secrets or environment variables before public deployment.

## Important scope
This is a synthetic defensive demonstration, not validated Stuxnet detection. It does not execute malware, connect to PLC/ICS devices, or control production equipment. Threshold alerts are not proof of a cyberattack.
