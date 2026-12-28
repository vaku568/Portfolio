from components import ui
from services import data

BLOCKS = [("Education", "education", "[Degree, institution and years]"),
          ("Technical Skills", "technical_skills", "[Skill] • [Skill] • [Skill]"),
          ("Areas of Interest", "areas_of_interest", "[Interest] • [Interest]"),
          ("Career Objectives", "career_objectives", "[Your career objectives]")]


def render():
    a = data.one("about_information")
    image = ui.photo(data.image_url("profile", a.get("photo_path")), "About photograph", "")
    blocks = "".join(
        f'<div><div class="num">{i}</div><h3>{title}</h3><p>{ui.text(a.get(key), empty)}</p></div>'
        for i, (title, key, empty) in enumerate(BLOCKS, 1))
    ui.html(f'<section class="wrap intro"><div><h1>GETTING TO KNOW ME</h1>'
            f'<p class="muted">{ui.text(a.get("about_me"), "[Your professional introduction]")}</p></div>{image}</section>'
            f'<section class="wrap quad">{blocks}</section>')
    ui.footer(data.one("profile"))
