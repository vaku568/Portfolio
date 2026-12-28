from components import ui
from services import data


def card(p):
    code = ui.button("Source code", p.get("github_url"), "ghost") if p.get("live_demo_url") else ""
    return (f'<article class="card">{ui.photo(data.image_url("projects", p.get("image_path")), "Project image", "")}'
            f'<h3>{ui.text(p.get("name"))}</h3><p>{ui.text(p.get("description"))}</p>'
            f'<p class="meta">{ui.text(p.get("technologies"))}<br>{ui.text(p.get("status"))}</p>'
            f'<div class="actions">{ui.button("View Project", p.get("live_demo_url") or p.get("github_url"))}{code}</div></article>')


def render():
    cards = "".join(card(p) for p in data.rows("projects"))
    body = f'<div class="wrap grid">{cards}</div>' if cards else \
        '<p class="wrap muted title">No projects have been added yet.</p>'
    ui.html(f'<section><h1 class="wrap title">FEATURED PROJECTS</h1>{body}</section>')
    ui.footer(data.one("profile"))
