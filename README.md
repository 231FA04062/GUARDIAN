# GUARDIAN — Data Centre & Cyber-Physical Monitoring Demo

GUARDIAN is a Python and Streamlit project for demonstrating synthetic infrastructure telemetry, rule-based anomaly scoring, monitoring dashboards, and alert/report workflows. It provides a safe, interactive environment for exploring how abnormal operating readings can be surfaced to an operator.

> **Project scope:** GUARDIAN uses generated demonstration data only. It does not connect to real data-centre equipment, PLCs, industrial control systems, or production networks. An anomaly is not proof of a cyberattack.

## Features

- **Operations dashboard:** current system status, anomaly score, temperature, daily detections, critical alerts, and recent events.
- **Simulation & detection:** start normal or abnormal synthetic scenarios, apply a manual temperature test, and tune detection sensitivities.
- **Live monitoring:** view telemetry and time-series trends while a scenario is running.
- **3D impact view:** display a system-specific equipment illustration and simulated thermal-impact state.
- **Alert centre:** review generated events and export alert history to CSV.
- **Incident reports:** generate reports automatically on abnormal/detection events or manually; download reports as JSON.
- **Five illustrative system profiles:** Centrifuge Array, Nuclear Reactor Core (Illustrative), Power Turbine, Water Treatment Pump, and Data Center.
- **Appearance settings:** Light, Dark, Midnight Blue, and Warm themes.
- **Optional notifications:** SMTP email and Twilio SMS test/delivery integration, when configured.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python 3.11 | Application logic and simulation |
| Streamlit | Multi-page interactive web interface |
| NumPy | Numeric calculations |
| Pandas | Alert/report tabular data and CSV export |
| Plotly | Monitoring trend charts |
| Matplotlib | Static 3D equipment illustrations |
| Requests | HTTP requests for notification integration |
| streamlit-autorefresh | Refresh the shared simulation clock |

## Application structure

```text
GUARDIAN/
├── app.py
├── requirements.txt
├── README.md
└── guardian/
    ├── config.py
    ├── engine.py
    ├── notifications.py
    ├── state.py
    ├── styles.py
    ├── visuals.py
    ├── assets/
    │   └── theme.css
    └── pages/
        ├── dashboard.py
        ├── simulation.py
        ├── live.py
        ├── impact.py
        ├── alerts.py
        ├── reports.py
        └── settings.py
```

## Run locally

### Requirements

- Windows 10/11, macOS, or Linux
- Python 3.11 recommended
- Git

### Windows PowerShell

Clone the repository and enter the project folder:

```powershell
git clone https://github.com/231FA04062/GUARDIAN.git
cd GUARDIAN
```

Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks virtual-environment activation, allow it for the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Install dependencies and launch the application:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit prints a local URL (normally http://localhost:8501). Open it in your browser.

### macOS / Linux

```bash
git clone https://github.com/231FA04062/GUARDIAN.git
cd GUARDIAN
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Quick walkthrough

1. Open **Dashboard** and select a monitored system from the sidebar.
2. Start **normal monitoring** to see baseline synthetic readings.
3. Open **Simulation & Detection** and run an **abnormal scenario**.
4. Review changing values in **Live Monitoring** and the equipment illustration in **3D Impact View**.
5. Open **Alert Centre** to inspect events and export CSV.
6. Open **Reports** to review or download generated JSON reports.
7. Use **Settings** to change the theme and configure optional notification tests.

## Email and SMS notifications

Notification options are available in **Settings**. Email uses SMTP (for Gmail, use an App Password); SMS uses the Twilio REST API and may incur provider charges.

**Credential handling note:** the current demo accepts notification credentials in the Streamlit interface and holds them in session state. This is not a production secret-management solution. Do not commit credentials, paste them into issues, or deploy this demo publicly with real credentials. For a production deployment, move secrets to a managed secret store or protected environment configuration, add authentication and authorization, and review notification-provider security and costs.

## Verification

The repository includes a GitHub Actions workflow that installs the declared dependencies on Python 3.11, compiles the Python modules, and checks that the application modules can be imported. This is a basic automated setup check; it is not a full browser/UI, integration, or real notification-delivery test.

For a local syntax check:

```powershell
python -m compileall -q app.py guardian
```

## Screenshots

Screenshots should show the actual running application. Add captures from your local GUARDIAN session to `docs/screenshots/` and then embed them here. Suggested captures:

- `dashboard.png` — Operations dashboard
- `simulation.png` — Simulation & Detection with an abnormal scenario
- `live-monitoring.png` — Live Monitoring with telemetry and trends
- `impact-view.png` — 3D Impact View
- `alert-centre.png` — Alert Centre with generated events

The screenshots are intentionally not fabricated; add genuine captures from the running app before using this section as a visual portfolio preview.

## Limitations and safety

- All sensor values and scenarios are synthetic and intended for demonstration.
- Detection is based on the project's configured thresholds and scoring logic; it is not a validated industrial intrusion-detection system.
- A warning or critical status indicates unusual simulated telemetry, not a confirmed attack or compromise.
- No malware is executed, and no real equipment, PLC, ICS, or production network is accessed.
- The project is an educational prototype, not a safety, reliability, or operational-control product.

## License

No license has been added yet. Unless a license is added to this repository, the default copyright rules apply; reuse and redistribution are not automatically granted.
