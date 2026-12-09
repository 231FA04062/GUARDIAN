import streamlit as st
from datetime import datetime
from ..state import today_items
from ..config import PROFILES

def render():
    s=st.session_state
    st.title("Operations dashboard")
    st.caption("A live summary of simulated incidents, detections and monitored infrastructure.")
    today=datetime.now().strftime("%Y-%m-%d")
    alerts_today=today_items(s.alerts,"time")
    reports_today=today_items(s.reports,"generated")
    abnormal_runs=sum(1 for r in reports_today if "Abnormal scenario" in r.get("reason","") or "abnormal scenario" in r.get("reason","").lower())
    detections=sum(1 for a in alerts_today if a["severity"] in ("WARNING","CRITICAL"))
    critical=sum(1 for a in alerts_today if a["severity"]=="CRITICAL")
    a,b,c,d=st.columns(4)
    a.metric("Abnormal scenarios today",abnormal_runs)
    b.metric("Detections today",detections)
    c.metric("Critical alerts today",critical)
    d.metric("Monitored systems",len(PROFILES))
    st.divider()
    left,right=st.columns([1.4,1])
    with left:
        st.subheader("Current system")
        x,y,z=st.columns(3)
        x.metric("Condition",s.status); y.metric("Anomaly score",f"{s.score}%"); z.metric("Temperature",f"{s.telemetry['temperature']:.1f} °C")
        st.caption(f"{s.selected_system} · Scenario: {s.mode}")
        if s.history:
            import plotly.graph_objects as go
            fig=go.Figure()
            fig.add_trace(go.Scatter(x=[r["time"] for r in s.history],y=[r["temperature"] for r in s.history],name="Temperature",mode="lines"))
            fig.add_trace(go.Scatter(x=[r["time"] for r in s.history],y=[r["score"] for r in s.history],name="Anomaly score",mode="lines",yaxis="y2"))
            fig.update_layout(template="plotly_dark" if s.theme in ("Dark","Midnight Blue") else "plotly_white",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=300,margin=dict(l=5,r=5,t=20,b=5),yaxis_title="Temperature °C",
                yaxis2=dict(title="Score %",overlaying="y",side="right"),legend=dict(orientation="h"))
            st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
        else:
            st.info("Start a normal or abnormal simulation to populate the live trend.")
    with right:
        st.subheader("Recent detections")
        if s.alerts:
            for alert in s.alerts[:5]:
                sev=alert["severity"].lower()
                st.markdown(f"""<div class="event-card {sev}"><b>{alert['severity']} · {alert['system']}</b><div>{alert['message']}</div><div class="small-muted">{alert['time']} · Score {alert['score']}%</div></div>""",unsafe_allow_html=True)
        else:
            st.info("No detections have been recorded today.")
    st.subheader("Simulation controls")
    c1,c2,c3=st.columns(3)
    from ..engine import start_scenario, stop_scenario
    if c1.button("Start normal monitoring",use_container_width=True):
        start_scenario("NORMAL"); st.rerun()
    if c2.button("Run abnormal scenario",type="primary",use_container_width=True):
        start_scenario("ATTACK"); st.rerun()
    if c3.button("Stop simulation",use_container_width=True):
        stop_scenario(); st.rerun()
    st.caption("All telemetry and scenarios are synthetic. Alerts indicate threshold anomalies, not confirmed cyberattacks.")
