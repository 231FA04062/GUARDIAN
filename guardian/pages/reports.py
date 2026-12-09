import json
import streamlit as st
import pandas as pd
from ..engine import make_report

def render():
    s=st.session_state
    st.title("Incident reports")
    st.caption("Reports are created automatically when an abnormal scenario starts and when a warning or critical condition is detected.")
    if st.button("Generate report now",type="primary"):
        make_report("User requested current status report")
        st.success("Current status report generated.")
    if s.reports:
        summary=[{"Generated":r["generated"],"System":r["system"],"Scenario":r["scenario"],
                  "Status":r["status"],"Score":r["score"],"Temperature °C":r["temperature"],
                  "Reason":r["reason"]} for r in s.reports]
        st.dataframe(pd.DataFrame(summary),use_container_width=True,hide_index=True)
        st.download_button("Download latest report (JSON)",json.dumps(s.reports[0],indent=2),
                           file_name="guardian_latest_report.json",mime="application/json")
        st.download_button("Download all reports (JSON)",json.dumps(s.reports,indent=2),
                           file_name="guardian_all_reports.json",mime="application/json")
    else:
        st.info("Reports will appear here as soon as a scenario or detection event is recorded.")
