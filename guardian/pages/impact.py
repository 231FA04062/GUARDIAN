import streamlit as st
from ..visuals import build_3d_model


def render():
    s = st.session_state
    st.title("3D Impact View")
    st.caption(
        "Live equipment visualization with operating telemetry, "
        "system thresholds, and simulated thermal impact."
    )

    image_data, impact, hot = build_3d_model()

    a, b, c = st.columns(3)
    a.metric("Selected System", s.selected_system)
    a.metric("Temperature", f"{s.telemetry.get('temperature', 0):.1f} ?C")
    c.metric("Thermal Impact", f"{impact*100:.1f}%")

    if s.status == "CRITICAL":
        st.error("CRITICAL: High simulated thermal impact detected.")
    elif s.status == "WARNING":
        st.warning("WARNING: Rising simulated thermal impact detected.")
    else:
        st.success("NORMAL: Equipment is within its normal simulated range.")

    st.image(image_data, use_container_width=True)

    st.caption(
        "The 3D model and parameter panel use the same session telemetry "
        "as Live Monitoring. All values are simulated project data."
    )
