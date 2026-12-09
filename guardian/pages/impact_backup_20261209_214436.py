import streamlit as st
from ..visuals import build_3d_model, impact_fraction

def render():
    s=st.session_state
    st.title("3D impact view")
    st.caption("The selected equipment model and thermal-impact colour are linked to the same telemetry used by Live Monitoring.")
    fig,impact,hot=build_3d_model()
    a,b,c=st.columns(3)
    a.metric("Selected model",s.selected_system)
    b.metric("Temperature",f"{s.telemetry['temperature']:.1f} °C")
    c.metric("Thermal impact",f"{impact*100:.0f}%")
    if s.status=="CRITICAL":
        st.error("Critical impact state — red indicates high simulated thermal impact.")
    elif s.status=="WARNING":
        st.warning("Warning impact state — amber indicates rising simulated thermal impact.")
    else:
        st.success("Normal impact state — model remains in its normal colour range.")
    st.plotly_chart(fig,use_container_width=True,config={"staticPlot":True,"displayModeBar":False,"responsive":True})
    st.caption("3D interaction is disabled to prevent accidental pinch-zoom or rotation on touch screens. Select a different system in the sidebar to change the model.")
