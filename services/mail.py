import smtplib
from email.message import EmailMessage

import streamlit as st


def send(to, subject, body, reply_to=None):
    cfg = st.secrets["email"]
    message = EmailMessage()
    message["From"] = cfg["address"]
    message["To"] = to
    message["Subject"] = " ".join(subject.split())  # no line breaks in headers
    if reply_to:
        message["Reply-To"] = reply_to
    message.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
        server.login(cfg["address"], cfg["app_password"])
        server.send_message(message)


def notify(m, to):
    send(to, f"Portfolio message: {m['subject']}",
         f"From: {m['name']} <{m['email']}>\n\n{m['body']}", m["email"])
