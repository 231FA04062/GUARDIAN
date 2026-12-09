import streamlit as st
import plotly.graph_objects as go

def render():
    s=st.session_state; t=s.telemetry
    st.title("Live monitoring")
    st.caption("Readings refresh automatically while a simulation is running.")
    a,b,c,d=st.columns(4)
    a.metric("Temperature",f"{t['temperature']:.1f} °C")
    b.metric("Anomaly score",f"{s.score}%")
    c.metric("System condition",s.status)
    d.metric("Scenario",s.mode)
    if s.selected_system=="Data Center":
        q,r,u,v=st.columns(4)
        q.metric("CPU",f"{t['cpu']:.1f}%"); r.metric("RAM",f"{t['ram']:.1f}%")
        u.metric("Fan speed",f"{t['fan']:.0f} RPM"); v.metric("Network",f"{t['network']:.0f}")
    else:
        q,r,u,v=st.columns(4)
        q.metric("RPM",f"{t['rpm']:.0f}" if t["rpm"] else "N/A")
        r.metric("Pressure",f"{t['pressure']:.2f}")
        u.metric("Vibration",f"{t['vibration']:.1f}")
        v.metric("Network",f"{t['network']:.0f}")
    if s.status=="CRITICAL": st.error("Critical telemetry threshold crossed. Review the generated alert.")
    elif s.status=="WARNING": st.warning("Warning telemetry threshold crossed.")
    else: st.success("Readings are currently within the configured normal range.")
    if s.history:
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=[r["time"] for r in s.history],y=[r["temperature"] for r in s.history],name="Temperature",mode="lines+markers"))
        fig.add_trace(go.Scatter(x=[r["time"] for r in s.history],y=[r["score"] for r in s.history],name="Anomaly score",mode="lines",yaxis="y2"))
        fig.update_layout(template="plotly_dark" if s.theme in ("Dark","Midnight Blue") else "plotly_white",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=360,margin=dict(l=5,r=5,t=20,b=5),yaxis_title="Temperature °C",
            yaxis2=dict(title="Anomaly score %",overlaying="y",side="right"),legend=dict(orientation="h"))
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    else: st.info("No readings yet. Run a scenario from Dashboard or Simulation & Detection.")
