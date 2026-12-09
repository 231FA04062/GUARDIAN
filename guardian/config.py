PROFILES = {
    "Centrifuge Array": dict(kind="centrifuge", normal=32, warning=40, critical=55, rpm=1000, pressure=1.2, vibration=8),
    "Nuclear Reactor Core (Illustrative)": dict(kind="reactor", normal=70, warning=82, critical=100, rpm=0, pressure=150, vibration=2),
    "Power Turbine": dict(kind="turbine", normal=60, warning=72, critical=85, rpm=3000, pressure=5, vibration=3),
    "Water Treatment Pump": dict(kind="pump", normal=45, warning=58, critical=75, rpm=1450, pressure=3, vibration=2),
    "Data Center": dict(kind="datacenter", normal=24, warning=30, critical=38, rpm=2400, pressure=1, vibration=1),
}

THEMES = {
    "Light": {
        "bg": "#f4f6f9", "surface": "#ffffff", "surface2": "#f8fafc",
        "text": "#172235", "muted": "#68778c", "border": "#e1e7ef",
        "accent": "#315fba", "accent_soft": "#eaf0ff", "sidebar": "#ffffff",
    },
    "Dark": {
        "bg": "#101722", "surface": "#182333", "surface2": "#202d40",
        "text": "#edf3fb", "muted": "#a5b2c4", "border": "#304057",
        "accent": "#86aaff", "accent_soft": "#263858", "sidebar": "#141e2c",
    },
    "Midnight Blue": {
        "bg": "#0d1726", "surface": "#14243a", "surface2": "#1b304c",
        "text": "#eaf2ff", "muted": "#9eb3ce", "border": "#2b4361",
        "accent": "#55a7e8", "accent_soft": "#1b3b59", "sidebar": "#101e31",
    },
    "Warm": {
        "bg": "#f7f2eb", "surface": "#fffdf9", "surface2": "#f5eee4",
        "text": "#352a22", "muted": "#817367", "border": "#e8ddd0",
        "accent": "#9a684b", "accent_soft": "#f2e6db", "sidebar": "#fffaf4",
    },
}
