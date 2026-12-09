import streamlit as st
from ..config import PROFILES
from ..engine import start_scenario, stop_scenario, evaluate

def render():
    s=st.session_state; p=PROFILES[s.selected_system]
    st.title("Simulation & detection")
    st.caption("Run repeatable synthetic operating scenarios and inspect how the detection rules respond.")
    st.info("Defensive demonstration only: no malware is executed and no PLC, industrial controller or production system is connected.")
    a,b,c=st.columns(3)
    if a.button("Run normal scenario",use_container_width=True):
        start_scenario("NORMAL"); st.rerun()
    if b.button("Run abnormal scenario",type="primary",use_container_width=True):
        start_scenario("ATTACK"); st.rerun()
    if c.button("Stop scenario",use_container_width=True):
        stop_scenario(); st.rerun()
    x,y,z=st.columns(3)
    x.metric("Simulation state",s.mode); y.metric("Detection status",s.status); z.metric("Anomaly score",f"{s.score}%")
    st.divider()
    st.subheader("Manual telemetry test")
    st.write("Set a test temperature and apply it to the selected system.")
    value=st.slider("Temperature (°C)",0.0,150.0,float(s.telemetry["temperature"]),.5)
    if st.button("Apply test reading"):
        s.telemetry["temperature"]=value
        evaluate()
        st.rerun()
    st.divider()
    st.subheader("Detection configuration")
    s.warning_threshold=st.number_input("Warning temperature threshold (°C)",0.0,150.0,float(s.warning_threshold),1.0)
    s.rpm_sensitivity=st.slider("RPM deviation sensitivity",5.0,60.0,float(s.rpm_sensitivity),1.0)
    s.pressure_sensitivity=st.slider("Pressure deviation sensitivity",5.0,80.0,float(s.pressure_sensitivity),1.0)
    s.vibration_sensitivity=st.slider("Vibration sensitivity",.5,5.0,float(s.vibration_sensitivity),.1)
    st.caption(f"Reference for {s.selected_system}: normal {p['normal']} °C · warning {p['warning']} °C · critical {p['critical']} °C.")
    if s.history:
        st.subheader("Latest simulated readings")
        st.dataframe(list(reversed(s.history[-12:])),use_container_width=True,hide_index=True)
