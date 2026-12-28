from components import ui
from services import data


def render():
    p = data.one("profile")
    name = ui.text(p.get("full_name"), "VAKDEVI VALLABHANENI").upper().replace(" ", "<br>", 1)
    actions = (ui.button("GitHub ↗", p.get("github_url"), "primary", ui.icon("github.svg", "image/svg+xml")) +
               ui.button("LinkedIn ↗", p.get("linkedin_url"), "ghost", ui.icon("linkedin.png", "image/png")))
    ui.html(f'<section class="wrap hero"><div><h1>{name}</h1>'
            f'<div class="role">{ui.text(p.get("designation"), "AI ENGINEER").upper()}</div>'
            f'<p class="muted">{ui.text(p.get("introduction"), "[Short professional introduction – added from the admin dashboard]")}</p>'
            f'<div class="actions">{actions}</div></div>'
            f'{ui.photo(data.image_url("profile", p.get("photo_path")), "Profile photograph", "portrait")}</section>')
