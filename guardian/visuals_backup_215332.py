import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .config import PROFILES
from .engine import score_readings
import streamlit as st



def impact_fraction():
    """Combined impact from every applicable telemetry parameter."""
    return float(score_readings()) / 100.0


def build_3d_model():
    s = st.session_state
    name = s.selected_system
    p = PROFILES[name]
    impact = impact_fraction()

    hot = "#e34b55" if impact >= .68 else "#e4a12e" if impact >= .28 else "#35b88c"
    metal = "#8da8c2"
    dark = "#344b65"

    fig = plt.figure(figsize=(9, 7), dpi=120)
    ax = fig.add_subplot(111, projection="3d")

    fig.patch.set_facecolor("#101722")
    ax.set_facecolor("#101722")

    def cylinder(radius, z0, z1, color=metal, x0=0, y0=0):
        theta = np.linspace(0, 2*np.pi, 48)
        z = np.linspace(z0, z1, 24)
        T, Z = np.meshgrid(theta, z)
        X = x0 + radius*np.cos(T)
        Y = y0 + radius*np.sin(T)
        ax.plot_surface(X, Y, Z, color=color, linewidth=0,
                        antialiased=True, shade=True)
        ax.plot(radius*np.cos(theta)+x0,
                radius*np.sin(theta)+y0,
                np.full_like(theta,z0), color=dark, linewidth=1.5)
        ax.plot(radius*np.cos(theta)+x0,
                radius*np.sin(theta)+y0,
                np.full_like(theta,z1), color=hot, linewidth=2.5)

    def box(x, y, z, dx, dy, dz, color):
        ax.bar3d(x, y, z, dx, dy, dz, color=color,
                 shade=True, edgecolor="#24384d", linewidth=.5)

    def ring(radius, z, color=None, width=3):
        theta = np.linspace(0, 2*np.pi, 100)
        ax.plot(radius*np.cos(theta), radius*np.sin(theta),
                np.full_like(theta,z), color=color or hot, linewidth=width)

    # Equipment base
    box(-1.5, -1.15, -2.0, 3.0, 2.3, .22, dark)

    kind = p["kind"]

    if kind == "centrifuge":
        cylinder(.68, -1.5, 1.45, metal)
        cylinder(.24, -1.7, 1.7, dark)
        for z in np.linspace(-1.25, 1.25, 7):
            ring(.84, z, hot, 2.5)
        for a in np.linspace(0, 2*np.pi, 10, endpoint=False):
            x, y = np.cos(a), np.sin(a)
            ax.plot([.25*x,.78*x],[.25*y,.78*y],
                    [-1.1,1.1],color=hot,linewidth=2.5)
        cylinder(.9, 1.45, 1.62, dark)

    elif kind == "reactor":
        cylinder(1.0, -1.5, 1.4, metal)
        cylinder(.72, -1.25, 1.15, "#557b9c")
        cylinder(.85, 1.4, 1.7, dark)
        ring(1.04, -1.35, hot, 4)
        ring(1.04, 1.25, hot, 4)
        for a in np.linspace(0, 2*np.pi, 12, endpoint=False):
            x, y = 1.12*np.cos(a), 1.12*np.sin(a)
            cylinder(.085, -1.35, 1.35, hot, x, y)

    elif kind == "turbine":
        cylinder(.18, -1.7, 1.75, dark)
        for z in [-1.35,-.72,-.08,.56,1.2]:
            cylinder(.78, z-.10, z+.10, metal)
            ring(.8, z, hot, 3)
            for a in np.linspace(0, 2*np.pi, 12, endpoint=False):
                ax.plot([.18*np.cos(a),.76*np.cos(a+.2)],
                        [.18*np.sin(a),.76*np.sin(a+.2)],
                        [z,z+.14],color=hot,linewidth=2)

    elif kind == "pump":
        box(-1.3,-.75,-1.1,1.35,1.5,1.9,metal)
        cylinder(.72,-.75,.75,"#6485a4",.65,0)
        cylinder(.36,-1.0,.95,dark,.65,0)
        ring(.74,-.65,hot,4)
        ring(.74,.62,hot,4)
        cylinder(.18,-1.5,1.45,metal,-1.0,0)
        box(-1.55,-.9,-1.4,.3,1.8,2.6,dark)
        for a in np.linspace(0,2*np.pi,8,endpoint=False):
            ax.plot([.65, .65+.6*np.cos(a)],
                    [0,.6*np.sin(a)],[0,.15],color=hot,linewidth=3)

    else:
        # Data-centre cabinet and six server trays
        box(-1.0,-.7,-1.7,2.0,1.4,3.4,dark)
        for z in np.linspace(-1.35,1.15,6):
            box(-.83,-.76,z,1.66,1.18,.30,
                "#547b9d" if impact < .68 else hot)
            for x in [-.58,-.25,.08,.41,.70]:
                ax.scatter([x],[-.80],[z+.15],color=hot,s=16)
            ax.plot([-.75,.75],[-.79,-.79],[z+.27,z+.27],
                    color="#b9e8ed",linewidth=2)

    # Thermal halo becomes more prominent with impact
    if impact > .02:
        theta = np.linspace(0, 2*np.pi, 60)
        for z in np.linspace(-1.8,1.8,8):
            r = 1.35 + impact*.25
            ax.plot(r*np.cos(theta),r*np.sin(theta),
                    np.full_like(theta,z),color=hot,
                    alpha=.12+.35*impact,linewidth=1.5)

    ax.set_xlim(-2.1,2.1)
    ax.set_ylim(-2.0,2.0)
    ax.set_zlim(-2.2,2.2)
    ax.set_box_aspect((1,1,1.15))
    ax.view_init(elev=23, azim=-55)
    ax.set_axis_off()

    status = "CRITICAL" if impact >= .68 else "WARNING" if impact >= .28 else "NORMAL"
    fig.suptitle(name + "  |  " + status,
                 color="white",fontsize=15,fontweight="bold",y=.94)
    fig.text(.5,.04,
             "SIMULATED THERMAL IMPACT: " + str(round(impact*100)) + "%",
             color=hot,ha="center",fontsize=11,fontweight="bold")

    output = io.BytesIO()
    fig.savefig(output,format="png",facecolor=fig.get_facecolor(),
                bbox_inches="tight",pad_inches=.2)
    plt.close(fig)
    output.seek(0)
    return output.getvalue(), impact, hot
