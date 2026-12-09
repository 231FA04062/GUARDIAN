import streamlit as st
from streamlit_autorefresh import st_autorefresh
from guardian.config import PROFILES
from guardian.state import init_state, reset_system
from guardian.styles import apply_theme
from guardian.engine import advance_one_tick
from guardian.pages import dashboard, simulation, live, impact, alerts, reports, settings

st.set_page_config(page_title="GUARDIAN | Data Centre & ICS Monitor",page_icon="🛡️",
                   layout="wide",initial_sidebar_state="expanded")
init_state()
s=st.session_state

# One shared simulation clock: every workspace sees the same telemetry state.
if s.mode in ("NORMAL","ATTACK"):
    st_autorefresh(interval=1000,key="guardian_shared_clock")
    advance_one_tick()

apply_theme(s.theme)

with st.sidebar:
    st.markdown('<div class="guardian-brand">GUARDIAN</div><div class="guardian-caption">CYBER-PHYSICAL MONITOR</div>',unsafe_allow_html=True)
    st.divider()
    page=st.radio("WORKSPACE",["Dashboard","Simulation & Detection","Live Monitoring","3D Impact View","Alert Centre","Reports","Settings"],label_visibility="visible")
    st.divider()
    systems=list(PROFILES)
    chosen=st.selectbox("MONITORED SYSTEM",systems,index=systems.index(s.selected_system))
    if chosen!=s.selected_system:
        reset_system(chosen)
        st.rerun()
    cls="normal" if s.status=="NORMAL" else "warning" if s.status=="WARNING" else "critical"
    st.markdown(f'<span class="status status-{cls}">{s.status}</span>',unsafe_allow_html=True)
    st.caption(f"Scenario: {s.mode}")
    st.divider()
    st.caption("Simulation only · no production equipment connection")

st.markdown(f"""
<div class="page-head">
  <div><div class="guardian-brand">GUARDIAN <span style="color:var(--accent)">/</span> Operations</div>
  <div class="guardian-caption">{s.selected_system} · Shared telemetry session</div></div>
  <div class="guardian-caption">SYSTEM STATUS: <b>{s.status}</b></div>
</div>
""",unsafe_allow_html=True)

pages={
    "Dashboard":dashboard.render,
    "Simulation & Detection":simulation.render,
    "Live Monitoring":live.render,
    "3D Impact View":impact.render,
    "Alert Centre":alerts.render,
    "Reports":reports.render,
    "Settings":settings.render,
}
pages[page]()

st.divider()
st.markdown('<div class="small-muted">GUARDIAN is an educational defensive simulation. Synthetic telemetry can reveal abnormal operating patterns but cannot establish that a cyberattack occurred. No malware, PLC or real industrial equipment is accessed.</div>',unsafe_allow_html=True)
