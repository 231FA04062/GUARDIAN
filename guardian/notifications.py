import smtplib, requests
from email.message import EmailMessage
import streamlit as st

def email_alert(subject, body):
    s = st.session_state
    required = [s.recipient_email, s.smtp_user, s.smtp_password]
    if not all(required):
        return False, "Complete recipient, sender and Gmail App Password in Settings."
    try:
        msg = EmailMessage()
        msg["Subject"], msg["From"], msg["To"] = subject, s.smtp_user, s.recipient_email
        msg.set_content(body)
        with smtplib.SMTP(s.smtp_host, int(s.smtp_port), timeout=15) as server:
            server.starttls()
            server.login(s.smtp_user, s.smtp_password)
            server.send_message(msg)
        return True, "Email sent."
    except Exception as exc:
        return False, f"Email delivery failed: {exc}"

def sms_alert(body):
    s = st.session_state
    if not all([s.twilio_sid, s.twilio_token, s.twilio_from, s.recipient_phone]):
        return False, "Complete Twilio details and destination number in Settings."
    try:
        url = f"https://api.twilio.com/2010-04-01/Accounts/{s.twilio_sid}/Messages.json"
        response = requests.post(url, data={"From": s.twilio_from, "To": s.recipient_phone, "Body": body},
                                 auth=(s.twilio_sid, s.twilio_token), timeout=15)
        response.raise_for_status()
        return True, "SMS accepted by Twilio."
    except Exception as exc:
        return False, f"SMS delivery failed: {exc}"

def deliver(alert):
    s = st.session_state
    if not s.notifications_enabled:
        return "Notifications disabled"
    body = (
        f"GUARDIAN {alert['severity']} ALERT\\nSystem: {alert['system']}\\n"
        f"Condition: {alert['message']}\\nTemperature: {alert['temperature']} C\\n"
        f"Anomaly score: {alert['score']}%\\nTime: {alert['time']}\\n"
        "Educational simulation only; this is not proof of a cyberattack."
    )
    results = []
    if s.email_enabled:
        ok, msg = email_alert(f"GUARDIAN - {alert['severity']} alert", body)
        results.append(f"Email {'sent' if ok else 'failed'}: {msg}")
    if s.sms_enabled:
        ok, msg = sms_alert(body)
        results.append(f"SMS {'sent' if ok else 'failed'}: {msg}")
    return " | ".join(results) if results else "No delivery channel enabled"
