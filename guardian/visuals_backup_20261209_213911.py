import numpy as np
import plotly.graph_objects as go
import streamlit as st
from .config import PROFILES

def impact_fraction():
    s = st.session_state
    p = PROFILES[s.selected_system]
    return float(np.clip((s.telemetry["temperature"]-p["normal"])/max(1,p["critical"]-p["normal"]),0,1))

def build_3d_model():
    s = st.session_state
    p, t = PROFILES[s.selected_system], s.telemetry
    impact = impact_fraction()
    hot = "#df4d55" if impact >= .68 else "#e0a13c" if impact >= .28 else "#4eaa91"
    base = "#7894b2"
    fig = go.Figure()
    u = np.linspace(0,2*np.pi,44)
    v = np.linspace(0,1,24)
    U,V = np.meshgrid(u,v)

    def shell(radius, height, z0=None, color=base, x0=0, y0=0):
        if z0 is None:
            z0 = -height / 2
        X=x0+radius*np.cos(U); Y=y0+radius*np.sin(U); Z=z0+height*V
        fig.add_trace(go.Surface(x=X,y=Y,z=Z,colorscale=[[0,hot if impact>.55 else color],[1,color]],
                                 showscale=False,opacity=.93,hoverinfo="skip"))

    def line_ring(z, radius, color="#c3d1df"):
        fig.add_trace(go.Scatter3d(x=radius*np.cos(u),y=radius*np.sin(u),z=np.full_like(u,z),
            mode="lines",line=dict(color=color,width=5),showlegend=False,hoverinfo="skip"))

    kind=p["kind"]
    if kind=="centrifuge":
        shell(.68,3.5,color="#708ba8"); shell(.23,2.8,color="#c0ccd9")
        for z in np.linspace(-1.25,1.25,6): line_ring(z,.88)
        for a in np.linspace(0,2*np.pi,10,endpoint=False):
            fig.add_trace(go.Scatter3d(x=[.2*np.cos(a),.78*np.cos(a)],y=[.2*np.sin(a),.78*np.sin(a)],z=[-.8,.8],
                mode="lines",line=dict(color=hot if impact>.3 else "#aebfd0",width=5),showlegend=False))
    elif kind=="reactor":
        shell(1.0,3.2,color="#718da9"); shell(.67,2.4,color="#9eb5c9")
        for a in np.linspace(0,2*np.pi,12,endpoint=False):
            x,y=1.12*np.cos(a),1.12*np.sin(a)
            shell(.1,2.8,z0=-1.4,color="#9cc2d1",x0=x,y0=y)
        line_ring(-1.6,1.15); line_ring(1.6,1.15)
    elif kind=="turbine":
        shell(.7,3.5,color="#7189a6"); shell(.17,4.0,color="#c2ccd8")
        for z in [-1.25,-.62,0,.62,1.25]:
            line_ring(z,.92)
            for a in np.linspace(0,2*np.pi,10,endpoint=False):
                fig.add_trace(go.Scatter3d(x=[.18*np.cos(a),.87*np.cos(a+.2)],y=[.18*np.sin(a),.87*np.sin(a+.2)],z=[z,z+.13],
                    mode="lines",line=dict(color=hot if impact>.4 else "#b1c1d0",width=5),showlegend=False))
    elif kind=="pump":
        shell(.86,1.8,z0=-.9,color="#708ca8"); shell(.32,.8,z0=-.4,color="#c1cfdb")
        for a in np.linspace(0,2*np.pi,7,endpoint=False):
            fig.add_trace(go.Scatter3d(x=[.25*np.cos(a),.8*np.cos(a+.45)],y=[.25*np.sin(a),.8*np.sin(a+.45)],z=[0,.15],
                mode="lines",line=dict(color=hot if impact>.35 else "#b6c7d7",width=8),showlegend=False))
        for x0,x1,z in [(-2,-.7,0),(.7,2,.3)]:
            fig.add_trace(go.Scatter3d(x=[x0,x1],y=[0,0],z=[z,z],mode="lines",line=dict(color="#63a9c5",width=16),showlegend=False))
    else:
        # Data-centre rack with frame and six server trays.
        for x in [-.9,.9]:
            for y in [-.62,.62]:
                fig.add_trace(go.Scatter3d(x=[x,x],y=[y,y],z=[-1.8,1.8],mode="lines",line=dict(color="#a5b6c9",width=9),showlegend=False))
        for z in np.linspace(-1.45,1.35,6):
            fig.add_trace(go.Mesh3d(x=[-.9,.9,.9,-.9],y=[-.62,-.62,.62,.62],z=[z,z,z,z],
                i=[0,0],j=[1,2],k=[2,3],color=hot if impact>.5 else "#6e8eae",opacity=.85,showscale=False))
            for x in [-.58,-.25,.08,.41,.72]:
                fig.add_trace(go.Scatter3d(x=[x],y=[-.65],z=[z+.08],mode="markers",
                    marker=dict(size=5,color=hot if impact>.35 else "#65b8a1"),showlegend=False))
    if impact > .02:
        phi=np.linspace(0,2*np.pi,28); zz=np.linspace(-2.1,2.1,12)
        P,Z=np.meshgrid(phi,zz); radius=1.25+impact*.35
        fig.add_trace(go.Scatter3d(x=(radius*np.cos(P)).ravel(),y=(radius*np.sin(P)).ravel(),z=Z.ravel(),
            mode="markers",marker=dict(size=2+impact*3,color=hot,opacity=.5),name="Thermal impact"))
    fig.update_layout(
        template="plotly_dark" if s.theme in ("Dark","Midnight Blue") else "plotly_white",
        height=490, autosize=True, margin=dict(l=0,r=0,t=5,b=0),
        paper_bgcolor="rgba(0,0,0,0)", font=dict(size=10),
        scene=dict(bgcolor="rgba(0,0,0,0)",xaxis=dict(visible=False),yaxis=dict(visible=False),
                   zaxis=dict(visible=False),aspectmode="data",camera=dict(eye=dict(x=1.6,y=1.7,z=1.25))),
        showlegend=False, uirevision=f"{s.selected_system}-{s.scenario_id}"
    )
    return fig, impact, hot
