from datetime import date

import streamlit as st

from components import ui
from services import admin, data
from views.inbox import inbox, sent_replies
from utils.validators import check_image, clean_doi, is_email, is_url

IMAGE_TYPES = ["jpg", "jpeg", "png", "webp"]


def attempt(action, done):
    """Run a change. On failure the form keeps what was typed."""
    try:
        action()
    except ValueError as error:
        st.error(str(error))
    except Exception:
        st.error("That didn't work. Your entries are still here. Check the connection and try again.")
    else:
        st.session_state.flash = done
        st.session_state.version = st.session_state.get("version", 0) + 1
        st.rerun()


def login():
    st.title("Admin sign in")
    with st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in", type="primary"):
            try:
                admin.sign_in(email.strip(), password)
            except Exception:
                st.error("Sign in failed. Check your email and password.")
            else:
                st.rerun()


def open_section(name):
    st.session_state.section = name


def overview():
    user = admin.client().auth.get_user().user
    st.caption("Signed in as")
    st.text(user.email)
    columns = st.columns(3)
    messages = admin.all_rows("messages")
    for i, name in enumerate(["projects", "publications", "internships", "achievements"]):
        columns[i % 3].metric(name.title(), len(admin.all_rows(name)))
    columns[1].metric("Messages", len(messages))
    columns[2].metric("Unread messages", [m["status"] for m in messages].count("new"))
    st.subheader("Quick actions")
    for column, (label, target) in zip(st.columns(4), [("Add project", "Projects"), ("Add achievement", "Achievements"),
                                                       ("Edit profile", "Profile"), ("Open inbox", "Messages")]):
        column.button(label, on_click=open_section, args=(target,))


def picker(label, key, bucket, path):
    """Uploader outside the form, so the preview appears before saving."""
    image = st.file_uploader(label, IMAGE_TYPES, key=f"{key}-{st.session_state.get('version', 0)}")
    if image:
        try:
            check_image(image.getvalue())
            st.image(image, caption="New image, not saved yet", width=240)
        except ValueError as error:
            st.error(str(error))
    elif path:
        st.image(data.image_url(bucket, path), caption="Current image", width=240)
    return image


def single(table, fields, photo_label):
    row = (admin.all_rows(table) or [None])[0]
    if not row:
        st.error("The starting record is missing. Run supabase/schema.sql.")
        return
    image = picker(photo_label, table, "profile", row.get("photo_path"))
    with st.form(table):
        values = {key: (st.text_area if area else st.text_input)(label, row.get(key) or "").strip()
                  for key, label, area in fields}
        if st.form_submit_button("Save changes", type="primary"):
            if any(k in values and not values[k] for k in ("full_name", "designation")):
                st.error("Name and designation are required.")
            elif any(values.get(k) and not is_url(values[k]) for k in ("github_url", "linkedin_url")):
                st.error("Links must be full addresses starting with https://")
            elif values.get("contact_email") and not is_email(values["contact_email"]):
                st.error("Enter a valid contact email.")
            else:
                values = {k: v or None for k, v in values.items()}
                attempt(lambda: admin.save(table, values, row["id"], image, "profile", "photo_path",
                                           row.get("photo_path")), "Changes saved.")


STATUSES = ["Completed", "In progress", "Planned"]
# table: (singular, [(column, label, kind, required)], (bucket, image column, image label))
RECORDS = {
    "projects": ("project", [("name", "Project name", "line", True), ("description", "Project description", "area", True),
                             ("technologies", "Technologies used", "line", True),
                             ("github_url", "GitHub repository URL", "line", True),
                             ("live_demo_url", "Live demo URL (optional)", "line", False),
                             ("status", "Project status", "status", True)], ("projects", "image_path", "Project image")),
    "publications": ("publication", [("title", "Publication title", "line", True), ("description", "Abstract", "area", True),
                                     ("doi", "DOI or DOI link", "line", True),
                                     ("publication_date", "Publication date (optional)", "date", False)], None),
    "internships": ("internship", [("organisation", "Organisation name", "line", True), ("role", "Internship role", "line", True),
                                   ("duration", "Duration", "line", True), ("description", "Description", "area", True),
                                   ("certificate_url", "Certificate URL (optional)", "line", False)],
                    ("profile", "logo_path", "Organisation logo (optional)")),
    "achievements": ("achievement", [("title", "Achievement title", "line", True),
                                     ("body", "Achievement description", "area", True),
                                     ("achieved_on", "Date (optional)", "date", False)], None),
}


def field(row, column, label, kind):
    value = row.get(column)
    if kind == "date":
        picked = st.date_input(label, date.fromisoformat(value) if value else None,
                               min_value=date(1990, 1, 1), max_value=date(2100, 1, 1))
        return picked.isoformat() if picked else ""
    if kind == "status":
        return st.selectbox(label, STATUSES, STATUSES.index(value or "Completed"))
    return (st.text_area if kind == "area" else st.text_input)(label, value or "").strip()


def record_form(table, row=None):
    noun, fields, picture = RECORDS[table]
    row = row or {}
    key = row.get("id") or f"new{st.session_state.get('version', 0)}"
    image, bucket, column, old = None, None, None, None
    if picture:
        bucket, column, label = picture
        old = row.get(column)
        image = picker(label, f"image-{table}-{key}", bucket, old)
    with st.form(f"{table}-{key}"):
        values = {c: field(row, c, label, kind) for c, label, kind, _ in fields}
        published = st.checkbox("Show on public website", row.get("published", True))
        if not st.form_submit_button("Save changes" if row else f"Add {noun}", type="primary"):
            return
        if any(required and not values[c] for c, _, _, required in fields):
            st.error("Fill in every required field.")
        elif table == "projects" and not (image or old):
            st.error("Choose a project image.")
        elif any(values.get(c) and not is_url(values[c]) for c in ("github_url", "live_demo_url", "certificate_url")):
            st.error("Links must be full addresses starting with https://")
        elif "doi" in values and not clean_doi(values["doi"]):
            st.error("Enter a valid DOI, for example 10.1000/xyz123.")
        else:
            if "doi" in values:
                values["doi"] = clean_doi(values["doi"])
                if any(r["doi"].lower() == values["doi"].lower() and r["id"] != row.get("id")
                       for r in admin.all_rows(table)):
                    st.error("A publication with this DOI already exists.")
                    return
            values = {c: value or None for c, value in values.items()}
            values["published"] = published
            attempt(lambda: admin.save(table, values, row.get("id"), image, bucket, column, old),
                    f"{noun.title()} saved.")


def records(table):
    noun, fields, picture = RECORDS[table]
    st.subheader(f"Add {'an' if noun[0] in 'ai' else 'a'} {noun}")
    record_form(table)
    st.subheader(f"Your {table}")
    rows = admin.all_rows(table)
    if not rows:
        st.info(f"No {table} yet. Add your first one above.")
    for row in rows:
        hidden = "" if row.get("published", True) else " (hidden)"
        with st.expander(f"{(row.get(fields[0][0]) or '')[:80]}{hidden}"):
            if table == "publications":
                st.caption(f"https://doi.org/{row['doi']}")
            record_form(table, row)
            sure = st.checkbox(f"I want to delete this {noun}", key=f"sure-{row['id']}")
            if st.button(f"Delete {noun}", key=f"del-{row['id']}", disabled=not sure):
                attempt(lambda: admin.delete(table, row["id"], picture and picture[0],
                                             row.get(picture[1]) if picture else None), f"{noun.title()} deleted.")


def account():
    with st.form("password"):
        new = st.text_input("New password", type="password")
        again = st.text_input("Repeat new password", type="password")
        if st.form_submit_button("Change password"):
            if len(new) < 12 or new != again:
                st.error("Use at least 12 characters and make both entries match.")
            else:
                attempt(lambda: admin.client().auth.update_user({"password": new}), "Password changed.")


SECTIONS = {
    "Overview": overview,
    "Profile": lambda: single("profile", [
        ("full_name", "Full name", False), ("designation", "Designation", False),
        ("introduction", "Short introduction", True), ("github_url", "GitHub URL", False),
        ("linkedin_url", "LinkedIn URL", False), ("contact_email", "Contact email", False)], "Profile photograph"),
    "About": lambda: single("about_information", [
        ("about_me", "About me", True), ("education", "Education", True),
        ("technical_skills", "Technical skills", True), ("areas_of_interest", "Areas of interest", True),
        ("career_objectives", "Career objectives", True)], "About photograph"),
    "Projects": lambda: records("projects"),
    "Publications": lambda: records("publications"),
    "Internships": lambda: records("internships"),
    "Achievements": lambda: records("achievements"),
    "Messages": inbox,
    "Email replies": sent_replies,
    "Account": account,
}


ADMIN_CSS = """
.stApp,header[data-testid="stHeader"]{background:var(--bg);color:var(--text)}
[data-testid="stSidebar"],[data-testid="stSidebar"]>div{background:var(--surface)}
.stApp :is(h1,h2,h3,label,label p,summary,summary p,[data-testid="stMetricValue"],[data-testid="stMetricLabel"] p,[data-testid="stText"],[data-testid="stCaptionContainer"] p,[data-testid="stHeader"] button,[data-testid="stSidebarCollapseButton"] button){color:var(--text)}
.stApp :is([data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"],[data-baseweb="select"]>div,input,textarea,[data-testid="stFileUploaderDropzone"]){background:var(--surface)!important;color:var(--text)!important;-webkit-text-fill-color:var(--text)}
[data-testid="stFileUploaderDropzone"] :is(span,small,div){color:var(--muted)}
[data-baseweb="popover"] :is(ul,li){background:var(--surface);color:var(--text)}
.stApp :is([data-testid="stForm"],[data-testid="stExpander"] details,[data-baseweb="input"],[data-baseweb="textarea"]){border-color:var(--line)}
[data-testid="stRadioOption"]:not(:has(input:checked))>div>div:first-child{background:var(--line)}
[data-testid="stSidebarCollapseButton"] *{color:var(--text)!important}
.stApp button[kind^=secondary]{background:var(--bg);color:var(--text);border-color:var(--line)}
.stApp button[kind^=primary]{background:#7CD5C4;border-color:#7CD5C4;color:#000}
.stApp button[kind^=primary] p{color:#000}
"""


def theme_switch(place):
    theme = "light" if st.query_params.get("theme") == "light" else "dark"
    other = "light" if theme == "dark" else "dark"
    tokens = "".join(f"--{k}:{v};" for k, v in ui.THEMES[theme].items())
    ui.html(f"<style>:root{{{tokens}}}{ADMIN_CSS}</style>")
    # Changing the query parameter reruns the app without a reload, so the login is kept.
    place.button(f"{other.title()} theme", on_click=lambda: st.query_params.update(theme=other))


def render():
    if "supabase" not in st.secrets:
        st.warning("Add your Supabase settings to .streamlit/secrets.toml first. See README.md.")
        return
    if not admin.signed_in():
        theme_switch(st)
        login()
        return
    choice = st.sidebar.radio("Dashboard", list(SECTIONS), key="section")
    theme_switch(st.sidebar)
    if st.sidebar.button("Sign out"):
        admin.sign_out()
        st.rerun()
    st.title(choice)
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))
    try:
        SECTIONS[choice]()
    except Exception:
        st.error("This section couldn't be loaded. Please try again.")
