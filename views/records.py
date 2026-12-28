from urllib.parse import quote

from components import ui
from services import data


def publication(r):
    link = "https://doi.org/" + quote(r["doi"], safe="/():;")
    return (f'<h3>{ui.text(r["title"])}</h3><p>{ui.text(r["description"])}</p>'
            f'<p>DOI: {ui.text(r["doi"])}<br>{ui.text(r.get("publication_date"))}</p>{ui.button("View Paper", link)}')


def internship(r):
    certificate = ui.button("View Certificate", r["certificate_url"]) if r.get("certificate_url") else ""
    logo = ui.photo(data.image_url("profile", r["logo_path"]), "Organisation logo", "orglogo") if r.get("logo_path") else ""
    return (f'{logo}<h3>{ui.text(r["role"])}</h3><div class="meta">{ui.text(r["organisation"])}<br>{ui.text(r["duration"])}</div>'
            f'<p>{ui.text(r["description"])}</p>{certificate}')


def achievement(r):
    return (f'<h3>{ui.text(r.get("title"))}</h3><div class="meta">{ui.text(r.get("achieved_on"))}</div>'
            f'<p>{ui.text(r.get("body"))}</p>')


def page(title, table, card, empty):
    def render():
        items = "".join(f'<article class="card item">{card(r)}</article>' for r in data.rows(table))
        body = items or f'<p class="muted title">{empty}</p>'
        ui.html(f'<section><h1 class="wrap title">{title}</h1><div class="wrap list">{body}</div></section>')
        ui.footer(data.one("profile"))
    return render


publications = page("RESEARCH PUBLICATIONS", "publications", publication, "No publications have been added yet.")
internships = page("INTERNSHIPS AND EXPERIENCE", "internships", internship, "No internships have been added yet.")
achievements = page("ACHIEVEMENTS", "achievements", achievement, "No achievements have been added yet.")
