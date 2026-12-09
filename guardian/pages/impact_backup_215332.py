import streamlit as st
import pandas as pd
from ..visuals import build_3d_model
from ..engine import parameter_analysis


def render():
    s = st.session_state
    st.title("3D Impact View")
    st.caption(
        "Combined equipment impact based on all applicable telemetry parameters."
    )

    image, impact, hot = build_3d_model()
    analysis = parameter_analysis()

    a, b, c = st.columns(3)
    a.metric("Selected model", s.selected_system)
    b.metric("Overall anomaly score", f"{impact*100:.0f}/100")
    c.metric("System status", s.status)

    if s.status == "CRITICAL":
        st.error("Critical condition: one or more telemetry parameters are severely abnormal.")
    elif s.status == "WARNING":
        st.warning("Warning condition: one or more telemetry parameters are outside their normal range.")
    else:
        st.success("Normal condition: monitored parameters are within the configured ranges.")

    st.image(image, width="stretch")

    st.subheader("Live sensor parameter analysis")
    table = pd.DataFrame(analysis)
    table.columns = ["Parameter", "Current Reading", "Unit", "Anomaly (%)", "Condition"]
    st.dataframe(table, width="stretch", hide_index=True)

    abnormal = [x for x in analysis if x["severity"] >= 35]
    st.subheader("Detected abnormal parameters")
    if abnormal:
        for item in abnormal:
            st.warning(
                f"{item['parameter']}: {item['value']} {item['unit']} "
                f"? anomaly severity {item['severity']:.0f}%"
            )
    else:
        st.success("No parameters currently exceed the warning severity level.")

    st.caption(
        "Synthetic telemetry demonstration. The impact score is a combined "
        "indicator and does not by itself prove a cyberattack."
    )
