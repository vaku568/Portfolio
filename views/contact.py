import logging
import uuid

import streamlit as st
from postgrest import ReturnMethod
from supabase import create_client

from components import ui
from services import data, mail
from utils.validators import is_email


def submit(values):
    cfg = st.secrets["supabase"]
    db = create_client(cfg["url"], cfg["anon_key"])
    row = {"id": str(uuid.uuid4()), **values}
    db.table("messages").insert(row, returning=ReturnMethod.minimal).execute()
    # The message is now saved. Email problems must not look like a failed submission.
    try:
        to = data.one("profile").get("contact_email") or st.secrets["email"]["address"]
        mail.notify(values, to)
        sent = True
    except Exception:
        logging.exception("Notification email failed")
        sent = False
    try:
        db.rpc("mark_notification", {"message_id": row["id"], "ok": sent}).execute()
    except Exception:
        logging.exception("Could not record notification status")


def render():
    ui.html('<h1 class="wrap title">CONTACT ME</h1>')
    version = st.session_state.get("contact_version", 0)
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        if st.session_state.pop("contact_sent", False):
            st.success("Thank you. Your message has been received.")
        with st.form(f"contact{version}"):
            values = {"name": st.text_input("Your name", max_chars=100),
                      "email": st.text_input("Email address", max_chars=254),
                      "subject": st.text_input("Subject", max_chars=200),
                      "body": st.text_area("Message", max_chars=5000, height=180)}
            trap = st.text_input("Leave this empty", key="website")
            if st.form_submit_button("Send Message", type="primary"):
                values = {k: v.strip() for k, v in values.items()}
                if not all(values.values()):
                    st.error("Fill in all four fields.")
                elif not is_email(values["email"]):
                    st.error("Enter a valid email address.")
                elif not trap:
                    try:
                        submit(values)
                    except Exception as error:
                        st.error("Too many messages. Please try again later." if "Too many" in str(error)
                                 else "Your message wasn't sent. Your text is still here, so please try again.")
                    else:
                        st.session_state.contact_sent = True
                        st.session_state.contact_version = version + 1
                        st.rerun()
    ui.footer(data.one("profile"))
