from datetime import datetime, timezone

import streamlit as st

from services import admin, mail


def update(table, row_id, values):
    if not admin.client().table(table).update(values).eq("id", row_id).execute().data:
        raise RuntimeError("Nothing was updated")


def reply(message, text):
    # Record first, so there is history even if something fails part way.
    record = admin.client().table("message_replies").insert(
        {"message_id": message["id"], "body": text, "delivery_status": "failed"}).execute().data[0]
    try:
        mail.send(message["email"], f"Re: {message['subject']}", text)
    except Exception:
        st.error("The email wasn't sent. Your reply is still here and the attempt is in the history.")
        return
    try:
        update("message_replies", record["id"],
               {"delivery_status": "sent", "sent_at": datetime.now(timezone.utc).isoformat()})
        update("messages", message["id"], {"status": "replied"})
    except Exception:
        st.warning("The email WAS sent, but its status couldn't be saved. Don't send it again.")
        return
    st.session_state.flash = "Reply sent."
    st.session_state.version = st.session_state.get("version", 0) + 1
    st.rerun()


def history(items):
    for r in items:
        when = (r.get("sent_at") or r["created_at"])[:16].replace("T", " ")
        st.caption(f"{'Sent' if r['delivery_status'] == 'sent' else 'Not sent'} · {when} UTC")
        st.text(r["body"])


def inbox():
    wanted = st.selectbox("Show", ["All", "New", "Read", "Replied"])
    replies = admin.all_rows("message_replies")
    rows = [m for m in admin.all_rows("messages") if wanted == "All" or m["status"] == wanted.lower()]
    if not rows:
        st.info("No messages here.")
    for m in rows:
        # st.text shows visitor input literally: no Markdown, links or images.
        preview = " ".join(m["body"].split())[:80]
        st.text(f"{m['status'].title()} · {m['created_at'][:10]} · {m['name']} <{m['email']}>\n{m['subject']}: {preview}")
        with st.expander(f"Open message {m['id'][:4]}"):
            st.text(f"From: {m['name']} <{m['email']}>\nSubject: {m['subject']}\n\n{m['body']}")
            if m["status"] == "new" and st.button("Mark as read", key=f"read-{m['id']}"):
                update("messages", m["id"], {"status": "read"})
                st.rerun()
            if m["notification_status"] != "sent" and st.button("Retry notification email", key=f"n-{m['id']}"):
                try:
                    mail.notify(m, st.secrets["email"]["address"])
                    update("messages", m["id"], {"notification_status": "sent"})
                    st.success("Notification sent.")
                except Exception:
                    st.error("The notification couldn't be sent. Check the email settings.")
            history([r for r in reversed(replies) if r["message_id"] == m["id"]])
            with st.form(f"reply-{m['id']}"):
                text = st.text_area("Reply", key=f"text-{m['id']}-{st.session_state.get('version', 0)}")
                if st.form_submit_button("Send Reply", type="primary"):
                    if text.strip():
                        reply(m, text.strip())
                    else:
                        st.error("Write a reply first.")
            sure = st.checkbox("I want to delete this message and its replies", key=f"sure-{m['id']}")
            if st.button("Delete message", key=f"del-{m['id']}", disabled=not sure):
                admin.delete("messages", m["id"])
                st.rerun()


def sent_replies():
    rows = admin.all_rows("message_replies")
    if not rows:
        st.info("No replies yet.")
    who = {m["id"]: m for m in admin.all_rows("messages")}
    for r in rows:
        m = who.get(r["message_id"], {})
        with st.container(border=True):
            st.text(f"To: {m.get('email', '')}\nSubject: {m.get('subject', '')}")
            history([r])
