import streamlit as st
import pandas as pd

def render():
    s=st.session_state
    st.title("Alert centre")
    st.caption("All generated events, severity levels and notification delivery outcomes.")
    a,b,c=st.columns(3)
    a.metric("All alerts",len(s.alerts))
    b.metric("Warnings",sum(x["severity"]=="WARNING" for x in s.alerts))
    c.metric("Critical",sum(x["severity"]=="CRITICAL" for x in s.alerts))
    if st.button("Clear alert history"):
        s.alerts=[]; st.rerun()
    if s.alerts:
        st.dataframe(pd.DataFrame(s.alerts),use_container_width=True,hide_index=True)
        st.download_button("Export alerts CSV",pd.DataFrame(s.alerts).to_csv(index=False),
                           file_name="guardian_alerts.csv",mime="text/csv")
    else:
        st.info("No alerts have been generated yet.")
