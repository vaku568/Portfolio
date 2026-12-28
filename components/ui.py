import base64
from html import escape
from pathlib import Path

import streamlit as st

THEMES = {
    "dark": dict(bg="#012F2C", surface="#0A3F3A", text="#FFFFFF", muted="#C7D5D3",
                 accent="#7CD5C4", line="#2A5A55", glow="#075942"),
    "light": dict(bg="#FFFFFF", surface="#EFF8F5", text="#010707", muted="#5D5D5D",
                  accent="#0B6B5F", line="#DDDDDD", glow="#DBF5EA"),
}
PAGES = ["Home", "About", "Projects", "Publications", "Internships", "Achievements", "Contact"]


ICONS = Path(__file__).parent.parent / "assets" / "icons"


def icon(name, mime):
    data = base64.b64encode((ICONS / name).read_bytes()).decode()
    return f'<img class="ico" src="data:{mime};base64,{data}" alt="">'


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def text(value, placeholder=""):
    return escape(value or placeholder).replace("\n", "<br>")


def safe_url(url):
    return escape(url) if url and url.startswith(("https://", "http://")) else ""


def button(label, url, kind="primary", icon=""):
    inner = f"{icon}{label}"
    if safe_url(url):
        return f'<a class="btn {kind}" href="{safe_url(url)}" target="_blank" rel="noopener">{inner}</a>'
    return f'<span class="btn {kind} off" title="Link not added yet">{inner}</span>'


def photo(url, label, css):
    body = f'<img src="{safe_url(url)}" alt="{label}">' if safe_url(url) else label
    return f'<div class="frame {css}">{body}</div>'


def style(theme):
    tokens = "".join(f"--{k}:{v};" for k, v in THEMES[theme].items())
    html(f"<style>:root{{{tokens}}}{CSS}</style>")


def href(page):
    return "./" if page == "Home" else page.lower()  # the default page lives at the root


def header(current, theme):
    q = f"?theme={theme}"
    links = "".join(
        f'<a class="{"on" if p == current else ""}" href="{href(p)}{q}" target="_self">{p}</a>'
        for p in PAGES)
    other = "light" if theme == "dark" else "dark"
    toggle = f'<a class="box" href="{href(current)}?theme={other}" target="_self">{other.title()}</a>'
    html(f'<header class="top"><a class="logo" href="./{q}" target="_self">Vakdevi</a>'
         f'<nav class="wide">{links}</nav><div class="tools">{toggle}'
         f'<details><summary class="box">Menu</summary><nav>{links}</nav></details></div></header>')


def footer(profile):
    links = "".join(
        f'<a href="{safe_url(profile.get(key))}" target="_blank" rel="noopener">{name} ↗</a>'
        if safe_url(profile.get(key)) else f"<span>{name} ↗</span>"
        for name, key in (("GitHub", "github_url"), ("LinkedIn", "linkedin_url")))
    html(f'<footer class="foot"><h3>Let’s Connect</h3><div>{links}</div>'
         f'<p>© {text(profile.get("full_name"), "Vakdevi Vallabhaneni")}</p></footer>')


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500&family=Plus+Jakarta+Sans:wght@700;800&display=swap');
header[data-testid="stHeader"],[data-testid="stToolbar"]{display:none}
.stApp{background:var(--bg);color:var(--text);font-family:Outfit,sans-serif}
[data-testid="stMainBlockContainer"]{max-width:100%;padding:0}
.stApp a{text-decoration:none;color:inherit}
.stApp h1,.stApp h2,.stApp h3{font-family:'Plus Jakarta Sans',sans-serif;color:var(--text);padding:0;margin:0}
.stApp p{margin:0}
.top,.wrap,.foot{padding-inline:max(20px,calc((100% - 1200px)/2))}
.top{height:88px;display:flex;align-items:center;justify-content:space-between;position:relative;z-index:5}
.logo{font:700 24px 'Plus Jakarta Sans',sans-serif}
nav{display:flex;gap:28px}.stApp nav a.on{color:var(--accent)}
.tools{display:flex;gap:10px}.box{display:block;border:1px solid var(--line);border-radius:11px;padding:12px 18px;cursor:pointer;list-style:none}
details{display:none}summary::-webkit-details-marker{display:none}
details nav{position:absolute;left:0;right:0;top:88px;flex-direction:column;gap:18px;padding:20px;background:var(--surface)}
.hero{display:grid;grid-template-columns:1fr 480px;gap:120px;align-items:center;min-height:720px;background:radial-gradient(circle at 10% 30%,var(--glow),transparent 38%)}
.stApp .hero h1{font-size:72px;line-height:1.2;font-weight:800}
.role{color:var(--accent);font:700 24px 'Plus Jakarta Sans',sans-serif;margin:24px 0}
.muted{color:var(--muted);font-size:18px}
.actions{display:flex;gap:12px;margin-top:32px;flex-wrap:wrap}
.stApp a.btn,.btn{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 20px;border-radius:12px;font-weight:500}
.stApp a.primary,.primary{background:#7CD5C4;color:#000}.ghost{border:1px solid var(--line)}.off{opacity:.55}
.ico{width:18px;height:18px}
.frame{background:var(--surface);border-radius:24px;display:flex;align-items:center;justify-content:center;color:var(--muted);overflow:hidden}
.frame img{width:100%;height:100%;object-fit:cover}
.portrait{height:560px;border:2px solid #7CD5C4;border-radius:32px}
.intro{display:grid;grid-template-columns:1fr 480px;gap:120px;align-items:center;padding-block:80px 48px}
.intro .frame{height:340px}.stApp h1.title,.stApp .intro h1{font-size:48px;line-height:1.2}.intro p{margin-top:20px}
.quad{display:grid;grid-template-columns:1fr 1fr;gap:32px 24px;padding-bottom:64px}
.num{width:44px;height:44px;border-radius:12px;background:linear-gradient(#14946A,#023A35);color:#fff;font:700 20px/44px 'Plus Jakarta Sans';text-align:center;margin-bottom:20px}
.stApp .quad h3,.stApp .card h3{font-size:20px;margin-bottom:12px}
.quad p,.card p{color:var(--muted)}
.stApp .title{text-align:center;padding-block:72px 64px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:56px 24px;padding-bottom:80px}
.card .frame{height:260px;margin-bottom:24px}.card .btn{margin-top:20px}
.foot{background:var(--surface);padding-block:48px}.stApp .foot h3{font-size:24px}
.foot div{display:flex;gap:16px;margin:16px 0;color:var(--accent)}.stApp .foot p{color:var(--muted)}
.stApp .card .meta{color:var(--accent);margin-top:12px}.card .actions{margin-top:20px}.card .actions .btn{margin:0}
.card .orglogo{width:64px;height:64px;border-radius:12px;margin-bottom:16px;font-size:0}
.list{display:grid;gap:20px;padding-bottom:80px}.card.item{background:var(--surface);border-radius:24px;padding:28px;overflow-wrap:anywhere}
.item p+p{margin-top:12px}.meta{color:var(--accent);margin-bottom:12px}
[data-testid="stForm"]{border-color:var(--line);margin-bottom:48px}
[data-testid="stHorizontalBlock"]{padding-inline:20px;box-sizing:border-box}
[data-testid="stForm"] label p{color:var(--text)}
[data-testid="stForm"] div[data-baseweb],[data-testid="stForm"] input,[data-testid="stForm"] textarea{background:var(--surface)!important;color:var(--text)!important;-webkit-text-fill-color:var(--text)}
button[kind^=primary]{background:#7CD5C4!important;border-color:#7CD5C4!important}button[kind^=primary] p{color:#000}
[data-testid="InputInstructions"]{display:none}.st-key-website{display:none}
@media(max-width:1100px){.wide{display:none}details{display:block}.grid{grid-template-columns:1fr 1fr}
.hero,.intro{grid-template-columns:1fr;gap:40px}.hero{padding-block:24px 40px}}
@media(max-width:640px){.grid,.quad{grid-template-columns:1fr}.stApp .hero h1{font-size:36px}
.stApp h1.title,.stApp .intro h1{font-size:24px}.portrait{height:420px}.intro{padding-top:40px}}
"""
