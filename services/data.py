import streamlit as st
from supabase import create_client


@st.cache_data(ttl=60, show_spinner=False)
def _fetch(table):
    cfg = st.secrets["supabase"]
    client = create_client(cfg["url"], cfg["anon_key"])
    query = client.table(table).select("*")
    return query.order("created_at", desc=True).execute().data


def rows(table):
    try:
        if "supabase" not in st.secrets:
            return []
    except FileNotFoundError:  # no secrets file yet
        return []
    try:
        return _fetch(table)
    except Exception:
        st.error("This content couldn't be loaded. Please refresh in a moment.")
        return []


def one(table):
    found = rows(table)
    return found[0] if found else {}


def image_url(bucket, path):
    return f"{st.secrets['supabase']['url']}/storage/v1/object/public/{bucket}/{path}" if path else ""
