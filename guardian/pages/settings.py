import streamlit as st
from ..config import THEMES, PROFILES
from ..notifications import email_alert, sms_alert

def render():
    s=st.session_state
    st.title("Settings")
    st.caption("Application appearance, alert delivery and system thresholds.")
    st.subheader("Appearance")
    selected=st.selectbox("Application theme",list(THEMES),index=list(THEMES).index(s.theme),key="theme_picker")
    if selected!=s.theme:
        s.theme=selected
        st.rerun()
    st.caption("Theme changes apply to the sidebar, dashboard, controls, cards and charts.")
    st.divider()
    st.subheader("Notification preferences")
    s.notifications_enabled=st.toggle("Enable outbound notifications",value=s.notifications_enabled)
    with st.expander("Email notifications",expanded=s.email_enabled):
        s.email_enabled=st.toggle("Send alerts by email",value=s.email_enabled)
        s.recipient_email=st.text_input("Recipient email",value=s.recipient_email)
        s.smtp_host=st.text_input("SMTP host",value=s.smtp_host)
        s.smtp_port=st.number_input("SMTP port",1,65535,int(s.smtp_port))
        s.smtp_user=st.text_input("Sender email / SMTP username",value=s.smtp_user)
        s.smtp_password=st.text_input("Gmail App Password",value=s.smtp_password,type="password")
        if st.button("Send test email"):
            ok,msg=email_alert("GUARDIAN test notification","This is a test message from Guardian.")
            st.success(msg) if ok else st.error(msg)
    with st.expander("SMS notifications (Twilio)",expanded=s.sms_enabled):
        s.sms_enabled=st.toggle("Send alerts by SMS",value=s.sms_enabled)
        s.recipient_phone=st.text_input("Recipient phone with country code",value=s.recipient_phone,placeholder="+91XXXXXXXXXX")
        s.twilio_sid=st.text_input("Twilio Account SID",value=s.twilio_sid)
        s.twilio_token=st.text_input("Twilio Auth Token",value=s.twilio_token,type="password")
        s.twilio_from=st.text_input("Twilio sender number",value=s.twilio_from,placeholder="+1XXXXXXXXXX")
        if st.button("Send test SMS"):
            ok,msg=sms_alert("GUARDIAN test notification. Educational simulation.")
            st.success(msg) if ok else st.error(msg)
    st.warning("Use a Gmail App Password, not your normal password. Do not paste credentials into chat. Twilio SMS may incur charges.")
    st.divider()
    st.subheader("System thresholds")
    p=PROFILES[s.selected_system]
    st.write(f"**{s.selected_system}**")
    st.dataframe([{"Level":"Normal reference","Temperature °C":p["normal"]},
                  {"Level":"Warning reference","Temperature °C":p["warning"]},
                  {"Level":"Critical reference","Temperature °C":p["critical"]}],
                 use_container_width=True,hide_index=True)
