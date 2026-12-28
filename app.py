import streamlit as st
from components import ui
from views import about, admin, contact, home, projects, records

st.set_page_config(page_title="Vakdevi Vallabhaneni", layout="wide")
pages = [st.Page(home.render, title="Home", url_path="home", default=True),
         st.Page(about.render, title="About", url_path="about"),
         st.Page(projects.render, title="Projects", url_path="projects")]
pages.append(st.Page(contact.render, title="Contact", url_path="contact"))
pages[3:3] = [st.Page(records.publications, title="Publications", url_path="publications"),
              st.Page(records.internships, title="Internships", url_path="internships"),
              st.Page(records.achievements, title="Achievements", url_path="achievements")]
private = st.Page(admin.render, title="Admin", url_path="admin")
pages.append(private)
page = st.navigation(pages, position="hidden")
theme = "light" if st.query_params.get("theme") == "light" else "dark"
if page.title != "Admin":
    ui.style(theme)
    ui.header(page.title, theme)
page.run()
