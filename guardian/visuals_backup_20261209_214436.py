import numpy as np
import plotly.graph_objects as go
import streamlit as st
from .config import PROFILES


def impact_fraction():
    s = st.session_state
    p = PROFILES[s.selected_system]
    temp = float(s.telemetry["temperature"])
    return float(np.clip(
        (temp - p["normal"]) / max(1, p["critical"] - p["normal"]),
        0, 1
    ))


def build_3d_model():
    s = st.session_state
    p = PROFILES[s.selected_system]
    impact = impact_fraction()

    hot = "#e34b55" if impact >= .68 else "#e4a12e" if impact >= .28 else "#35b88c"
    metal = "#91a9c2"
    dark = "#344b65"
    accent = hot

    fig = go.Figure()
    u = np.linspace(0, 2*np.pi, 48)

    def box(x0, x1, y0, y1, z0, z1, color, opacity=1):
        x = [x0,x1,x1,x0,x0,x1,x1,x0]
        y = [y0,y0,y1,y1,y0,y0,y1,y1]
        z = [z0,z0,z0,z0,z1,z1,z1,z1]
        faces = [
            (0,1,2),(0,2,3),(4,6,5),(4,7,6),
            (0,4,5),(0,5,1),(1,5,6),(1,6,2),
            (2,6,7),(2,7,3),(3,7,4),(3,4,0)
        ]
        fig.add_trace(go.Mesh3d(
            x=x,y=y,z=z,
            i=[f[0] for f in faces],
            j=[f[1] for f in faces],
            k=[f[2] for f in faces],
            color=color, opacity=opacity,
            flatshading=True, showscale=False,
            lighting=dict(ambient=.55,diffuse=.8,specular=.35,
                          roughness=.55,fresnel=.15),
            hoverinfo="skip"
        ))

    def cylinder(radius, z0, z1, color, x0=0, y0=0):
        n = 48
        a = np.linspace(0, 2*np.pi, n, endpoint=False)
        x = list(x0 + radius*np.cos(a)) + list(x0 + radius*np.cos(a))
        y = list(y0 + radius*np.sin(a)) + list(y0 + radius*np.sin(a))
        z = [z0]*n + [z1]*n
        ii, jj, kk = [], [], []
        for q in range(n):
            r = (q+1) % n
            ii += [q, q+n]
            jj += [r, r+n]
            kk += [r+n, r]
        for q in range(1,n-1):
            ii += [0, n]
            jj += [q, q+1]
            kk += [q+1, q]
        fig.add_trace(go.Mesh3d(
            x=x,y=y,z=z,i=ii,j=jj,k=kk,
            color=color,opacity=.98,showscale=False,
            flatshading=False,
            lighting=dict(ambient=.5,diffuse=.85,specular=.5,
                          roughness=.35),
            hoverinfo="skip"
        ))

    def ring(radius, z, color=accent, width=7):
        fig.add_trace(go.Scatter3d(
            x=radius*np.cos(u), y=radius*np.sin(u),
            z=np.full_like(u,z), mode="lines",
            line=dict(color=color,width=width),
            showlegend=False,hoverinfo="skip"
        ))

    def rod(x0,y0,z0,x1,y1,z1,color=metal,width=7):
        fig.add_trace(go.Scatter3d(
            x=[x0,x1],y=[y0,y1],z=[z0,z1],
            mode="lines",line=dict(color=color,width=width),
            showlegend=False,hoverinfo="skip"
        ))

    # Common equipment foundation
    box(-1.65,1.65,-1.25,1.25,-2.05,-1.82,dark)
    box(-1.48,1.48,-1.08,1.08,-1.82,-1.72,metal)

    kind = p["kind"]

    if kind == "centrifuge":
        cylinder(.68,-1.45,1.55,metal)
        cylinder(.24,-1.65,1.75,dark)
        for z in np.linspace(-1.3,1.35,7):
            ring(.82,z,accent,6)
        for a in np.linspace(0,2*np.pi,10,endpoint=False):
            x,y = np.cos(a),np.sin(a)
            rod(.25*x,.25*y,-1.2,.78*x,.78*y,1.2,accent,5)
        cylinder(.9,1.48,1.62,dark)

    elif kind == "reactor":
        cylinder(1.0,-1.55,1.45,metal)
        cylinder(.72,-1.25,1.18,"#557b9c")
        cylinder(.82,1.42,1.72,dark)
        ring(1.02,-1.35,accent,8)
        ring(1.02,1.25,accent,8)
        for a in np.linspace(0,2*np.pi,12,endpoint=False):
            x,y = 1.12*np.cos(a),1.12*np.sin(a)
            cylinder(.085,-1.35,1.35,accent,x,y)
        for z in [-1.6,1.72]:
            ring(1.12,z,metal,8)

    elif kind == "turbine":
        cylinder(.19,-1.7,1.75,dark)
        for z in [-1.35,-.72,-.08,.56,1.2]:
            cylinder(.78,z-.10,z+.10,metal)
            ring(.8,z,accent,5)
            for a in np.linspace(0,2*np.pi,12,endpoint=False):
                rod(.18*np.cos(a),.18*np.sin(a),z,
                    .76*np.cos(a+.2),.76*np.sin(a+.2),z+.14,
                    accent,5)
        cylinder(.38,1.5,1.8,dark)

    elif kind == "pump":
        box(-1.35,.05,-.78,.78,-1.2,1.05,metal)
        cylinder(.72,-.78,.75,"#6485a4",.62,0)
        cylinder(.37,-1.0,.95,dark,.62,0)
        ring(.74,-.65,accent,7)
        ring(.74,.62,accent,7)
        cylinder(.18,-1.55,1.55,metal,-1.0,0)
        box(-1.55,-1.3,-.9,.9,-1.4,1.25,dark)
        for a in np.linspace(0,2*np.pi,8,endpoint=False):
            rod(.62,.0,0,.62+.62*np.cos(a),.62*np.sin(a),.15,accent,7)

    else:
        # Data centre cabinet with six clearly visible server units
        box(-1.05,1.05,-.72,.72,-1.68,1.72,dark)
        for x in [-.98,.98]:
            for y in [-.66,.66]:
                rod(x,y,-1.62,x,y,1.65,metal,9)
        for z in np.linspace(-1.35,1.15,6):
            box(-.88,.88,-.78,.48,z,z+.32,
                "#547b9d" if impact < .68 else accent)
            box(-.72,.72,-.805,-.77,z+.07,z+.25,accent)
            for x in [-.58,-.3,0,.3,.58]:
                fig.add_trace(go.Scatter3d(
                    x=[x],y=[-.83],z=[z+.16],
                    mode="markers",
                    marker=dict(size=5,color="#b9e8ed"),
                    showlegend=False,hoverinfo="skip"
                ))
        box(-1.12,1.12,-.82,-.72,-1.75,-1.65,metal)

    # Thermal halo surrounding the selected equipment
    if impact > .02:
        phi, theta = np.meshgrid(
            np.linspace(0,2*np.pi,36),
            np.linspace(0,np.pi,18)
        )
        radius = 1.35 + .35*impact
        x = radius*np.sin(theta)*np.cos(phi)
        y = radius*np.sin(theta)*np.sin(phi)
        z = 1.8*np.cos(theta)
        fig.add_trace(go.Surface(
            x=x,y=y,z=z,
            colorscale=[[0,hot],[1,hot]],
            opacity=.10 + .15*impact,
            showscale=False,hoverinfo="skip"
        ))

    is_dark = s.theme in ("Dark","Midnight Blue")
    background = "#101722" if is_dark else "#f4f6f9"
    foreground = "#edf3fb" if is_dark else "#26364a"

    fig.update_layout(
        height=650,
        autosize=True,
        margin=dict(l=0,r=0,t=10,b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=foreground,size=12),
        scene=dict(
            bgcolor=background,
            xaxis=dict(visible=False,range=[-2.2,2.2]),
            yaxis=dict(visible=False,range=[-2.0,2.0]),
            zaxis=dict(visible=False,range=[-2.3,2.2]),
            aspectmode="manual",
            aspectratio=dict(x=1,y=1,z=1.25),
            camera=dict(eye=dict(x=1.8,y=2.0,z=1.35))
        ),
        showlegend=False,
        uirevision=f"{s.selected_system}-{s.scenario_id}"
    )
    return fig, impact, hot
