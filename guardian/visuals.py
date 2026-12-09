import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import streamlit as st
from .config import PROFILES


def impact_fraction():
    s = st.session_state
    profile = PROFILES[s.selected_system]
    temperature = float(s.telemetry.get("temperature", profile["normal"]))
    return float(np.clip(
        (temperature - profile["normal"]) /
        max(1, profile["critical"] - profile["normal"]),
        0, 1
    ))


def cylinder(ax, x, y, z, radius, height, color, resolution=32):
    theta = np.linspace(0, 2 * np.pi, resolution)
    levels = np.linspace(z, z + height, 12)
    T, Z = np.meshgrid(theta, levels)
    X = x + radius * np.cos(T)
    Y = y + radius * np.sin(T)
    ax.plot_surface(X, Y, Z, color=color, linewidth=0, shade=True,
                    alpha=0.95, antialiased=True)
    ax.plot(x + radius * np.cos(theta),
            y + radius * np.sin(theta),
            np.full_like(theta, z + height),
            color=color, linewidth=0.8)


def box(ax, x, y, z, dx, dy, dz, color):
    vertices = [
        [x, y, z], [x+dx, y, z], [x+dx, y+dy, z], [x, y+dy, z],
        [x, y, z+dz], [x+dx, y, z+dz],
        [x+dx, y+dy, z+dz], [x, y+dy, z+dz]
    ]
    faces = [
        [vertices[i] for i in face] for face in
        [(0,1,2,3), (4,5,6,7), (0,1,5,4),
         (1,2,6,5), (2,3,7,6), (3,0,4,7)]
    ]
    collection = Poly3DCollection(
        faces, facecolors=color, edgecolors="#263746",
        linewidths=0.8, alpha=0.98
    )
    ax.add_collection3d(collection)


def ring(ax, radius, z, color, width=2.0):
    t = np.linspace(0, 2*np.pi, 100)
    ax.plot(radius*np.cos(t), radius*np.sin(t),
            np.full_like(t, z), color=color, linewidth=width)


def draw_equipment(ax, kind, color, accent):
    # Centrifuge Array
    if kind == "centrifuge":
        cylinder(ax, 0, 0, 0.1, 0.75, 2.5, "#647c91")
        cylinder(ax, 0, 0, 0.1, 0.25, 2.8, accent)
        for z in [0.35, 0.8, 1.25, 1.7, 2.2, 2.55]:
            ring(ax, 0.78, z, color, 2.5)
        for angle in np.linspace(0, 2*np.pi, 8, endpoint=False):
            x, y = 0.56*np.cos(angle), 0.56*np.sin(angle)
            cylinder(ax, x, y, 0.2, 0.075, 2.3, "#9bb0c2", 16)

    # Illustrative Reactor Core
    elif kind == "reactor":
        cylinder(ax, 0, 0, 0.1, 0.95, 2.7, "#71869b")
        cylinder(ax, 0, 0, 0.25, 0.55, 2.35, accent)
        cylinder(ax, 0, 0, 2.75, 1.0, 0.18, "#a8bac9")
        for angle in np.linspace(0, 2*np.pi, 8, endpoint=False):
            x, y = 0.72*np.cos(angle), 0.72*np.sin(angle)
            cylinder(ax, x, y, 0.4, 0.055, 2.1, "#d2dce5", 12)
        ring(ax, 0.98, 0.35, color, 2.5)
        ring(ax, 0.98, 2.45, color, 2.5)

    # Power Turbine
    elif kind == "turbine":
        cylinder(ax, 0, 0, 0.15, 0.18, 2.7, "#c1ccd5")
        for z in [0.45, 0.85, 1.25, 1.65, 2.05, 2.45]:
            cylinder(ax, 0, 0, z, 0.72, 0.13, "#758ba0")
            ring(ax, 0.72, z+0.07, color, 2)
            for angle in np.linspace(0, 2*np.pi, 10, endpoint=False):
                t = angle + z
                x, y = 0.4*np.cos(t), 0.4*np.sin(t)
                box(ax, x-0.04, y-0.04, z+0.12, 0.38, 0.08, 0.06, accent)

    # Water Treatment Pump
    elif kind == "pump":
        box(ax, -0.65, -0.55, 0.25, 1.3, 1.1, 1.25, "#647e94")
        cylinder(ax, 0, 0, 1.5, 0.55, 0.55, accent)
        cylinder(ax, 0, 0, 2.05, 0.22, 0.6, "#a8bac9")
        cylinder(ax, 0, 0, 0.05, 0.42, 0.2, "#a8bac9")
        # Pipework
        ax.plot([-0.45, -0.45, 0.45], [0, 0, 0],
                [1.8, 2.45, 2.45], color=color, linewidth=7)
        ax.plot([0.45, 0.85, 0.85], [0, 0, 0],
                [1.8, 1.8, 2.45], color="#9aafc0", linewidth=7)

    # Data Center Rack
    elif kind == "datacenter":
        box(ax, -0.8, -0.48, 0.05, 1.6, 0.95, 2.8, "#647b91")
        for i in range(6):
            z = 0.25 + i*0.42
            box(ax, -0.67, -0.505, z, 1.34, 0.08, 0.3, "#253747")
            for j in range(5):
                box(ax, -0.55+j*0.24, -0.54, z+0.1,
                    0.1, 0.035, 0.035, accent if j == 0 else "#8fa6b9")
        for x in [-0.72, 0.72]:
            ax.plot([x, x], [-0.55, -0.55], [0.1, 2.8],
                    color=color, linewidth=2.5)


def build_3d_model():
    s = st.session_state
    profile = PROFILES[s.selected_system]
    telemetry = s.telemetry
    impact = impact_fraction()

    status = str(s.status).upper()
    if status == "CRITICAL":
        hot = "#e34b55"
    elif status == "WARNING":
        hot = "#e5a12e"
    else:
        hot = "#35b88c"

    theme = str(s.get("theme", "Light")).lower()
    dark = theme in ["dark", "midnight blue"]
    background = "#111b29" if dark else "#f3f5f7"
    foreground = "#edf2f7" if dark else "#263747"
    panel = "#1c2a3a" if dark else "#ffffff"

    fig = plt.figure(figsize=(13, 7.2), facecolor=background)
    ax = fig.add_axes([0.015, 0.08, 0.59, 0.83], projection="3d")
    ax.set_facecolor(background)

    draw_equipment(ax, profile["kind"], hot, "#93a9bb")
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_zlim(0, 3.2)
    ax.set_box_aspect((1, 1, 1.15))
    ax.view_init(elev=23, azim=-55)
    ax.set_axis_off()

    # Heading
    fig.text(0.04, 0.95, s.selected_system,
             color=foreground, fontsize=17, weight="bold")
    fig.text(0.04, 0.91, "3D EQUIPMENT MODEL  |  LIVE SIMULATED TELEMETRY",
             color=hot, fontsize=8, weight="bold")

    # Parameter panel
    fig.text(0.65, 0.88, "OPERATING PARAMETERS",
             color=foreground, fontsize=12, weight="bold")

    units = {
        "temperature": "?C", "cpu_usage": "%", "ram_usage": "%",
        "cpu_temperature": "?C", "fan_speed": "RPM",
        "rpm": "RPM", "pressure": "bar", "vibration": "mm/s",
        "power_consumption": "kW", "network_traffic": "Mbps",
        "disk_usage": "%", "latency": "ms"
    }

    display_names = {
        "temperature": "Temperature",
        "cpu_usage": "CPU Usage",
        "ram_usage": "RAM Usage",
        "cpu_temperature": "CPU Temperature",
        "fan_speed": "Fan Speed",
        "rpm": "Rotational Speed",
        "pressure": "Pressure",
        "vibration": "Vibration",
        "power_consumption": "Power Consumption",
        "network_traffic": "Network Traffic",
        "disk_usage": "Disk Usage",
        "latency": "Network Latency"
    }

    rows = []
    # Show every telemetry value available
    for key, value in telemetry.items():
        if isinstance(value, (int, float, np.integer, np.floating)):
            name = display_names.get(key, key.replace("_", " ").title())
            unit = units.get(key, "")
            rows.append((name, f"{float(value):,.2f} {unit}".strip()))

    # Include profile settings and thresholds as well
    profile_labels = {
        "normal": "Normal Temp Limit",
        "warning": "Warning Temp Limit",
        "critical": "Critical Temp Limit",
        "rpm": "Profile RPM",
        "pressure": "Profile Pressure",
        "vibration": "Profile Vibration"
    }
    for key, value in profile.items():
        if key == "kind":
            continue
        name = profile_labels.get(key, key.replace("_", " ").title())
        unit = "?C" if key in ["normal", "warning", "critical"] else units.get(key, "")
        rows.append((name, f"{value} {unit}".strip()))

    # Avoid an overly tall panel while retaining all values
    if not rows:
        rows = [("Telemetry", "No numeric readings available")]

    y = 0.82
    line_gap = min(0.047, 0.68 / max(len(rows), 1))
    for index, (name, value) in enumerate(rows):
        fig.text(0.66, y, name, color=foreground, fontsize=8.5)
        fig.text(0.96, y, value, color=hot if "temperature" in name.lower()
                 else foreground, fontsize=8.5, ha="right", weight="bold")
        y -= line_gap

    # Status and impact summary
    fig.text(0.65, 0.12, f"SYSTEM STATUS: {status}",
             color=hot, fontsize=11, weight="bold")
    fig.text(0.65, 0.075, f"THERMAL IMPACT: {impact*100:.1f}%",
             color=foreground, fontsize=10, weight="bold")

    # Impact bar
    fig.add_axes([0.65, 0.045, 0.31, 0.014], facecolor=panel)
    bar = fig.add_axes([0.65, 0.045, max(0.005, 0.31*impact), 0.014])
    bar.set_facecolor(hot)
    bar.set_xticks([])
    bar.set_yticks([])
    for spine in bar.spines.values():
        spine.set_visible(False)

    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=170,
                facecolor=background, bbox_inches="tight")
    plt.close(fig)
    output.seek(0)
    return output.getvalue(), impact, hot

