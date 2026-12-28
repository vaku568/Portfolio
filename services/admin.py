import uuid

import streamlit as st
from supabase import create_client

from services import data
from utils.validators import check_image


def client():
    # One client per browser session. Never cache it globally: it holds the login.
    if "db" not in st.session_state:
        cfg = st.secrets["supabase"]
        st.session_state.db = create_client(cfg["url"], cfg["anon_key"])
    return st.session_state.db


def signed_in():
    try:
        return bool("db" in st.session_state and client().auth.get_session()
                    and client().rpc("is_admin").execute().data)
    except Exception:
        return False


def sign_in(email, password):
    client().auth.sign_in_with_password({"email": email, "password": password})
    if not client().rpc("is_admin").execute().data:
        sign_out()
        raise PermissionError("Not an administrator")


def sign_out():
    try:
        client().auth.sign_out()
    finally:
        st.session_state.clear()


def all_rows(table):
    return client().table(table).select("*").order("created_at", desc=True).execute().data


def save(table, values, row_id=None, image=None, bucket=None, column=None, old_path=None):
    """Insert or update a row, keeping storage and the database in step."""
    path = None
    if image:
        content = image.getvalue()
        ext, mime = check_image(content)
        path = f"{uuid.uuid4().hex}.{ext}"
        client().storage.from_(bucket).upload(path, content, {"content-type": mime})
        values = {**values, column: path}
    try:
        query = client().table(table)
        query = query.update(values).eq("id", row_id) if row_id else query.insert(values)
        if not query.execute().data:
            raise RuntimeError("Nothing was saved")
    except Exception:
        if path:
            remove_image(bucket, path)
        raise
    if path and old_path:
        remove_image(bucket, old_path)
    data._fetch.clear()


def remove_image(bucket, path):
    try:
        client().storage.from_(bucket).remove([path])
    except Exception:
        st.toast("An unused image could not be removed from storage.")


def delete(table, row_id, bucket=None, path=None):
    if not client().table(table).delete().eq("id", row_id).execute().data:
        raise RuntimeError("Nothing was deleted")
    if path:
        remove_image(bucket, path)
    data._fetch.clear()
