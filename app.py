"""
DESIGN A - "UniPortal Nova"
A modern SaaS-style student management console for the University ERP.

Visual language
  - Soft slate canvas with ambient color glows
  - White cards, 18px radii, 1px hairlines, gentle shadows
  - Indigo -> violet -> teal gradient accent, used sparingly
  - Inter typeface, strong numerals, small uppercase eyebrows
  - Pill navigation in a deep navy sidebar, light/dark appearance switch
"""

import html
import textwrap
from collections import Counter

import streamlit as st

from student_management import (
    add_student,
    view_students,
    search_student,
    update_student,
    delete_student,
    get_student_profile,
)

# ---------------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="UniPortal | Student Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def md(markup, unsafe_allow_html=True):
    """Render HTML without letting Markdown turn indented blocks into code."""
    text = textwrap.dedent(str(markup))
    lines = [line.strip() for line in text.strip().splitlines()]
    st.markdown("\n".join(line for line in lines if line), unsafe_allow_html=unsafe_allow_html)


def esc(value):
    return html.escape(str(value))


def initials(name):
    parts = [p for p in str(name).split() if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


AVATAR_COLORS = [
    ("#eef2ff", "#4338ca"),
    ("#ecfdf5", "#047857"),
    ("#fff7ed", "#c2410c"),
    ("#fdf2f8", "#be185d"),
    ("#eff6ff", "#1d4ed8"),
    ("#f5f3ff", "#6d28d9"),
]


def avatar(name, size=40):
    bg, fg = AVATAR_COLORS[sum(ord(c) for c in str(name)) % len(AVATAR_COLORS)]
    return (
        f'<span class="avatar" style="width:{size}px;height:{size}px;'
        f'background:{bg};color:{fg};font-size:{int(size * 0.36)}px;">'
        f"{esc(initials(name))}</span>"
    )


def banner(kind, message):
    icons = {"ok": "✓", "warn": "!", "err": "×", "info": "i"}
    md(
        f'<div class="banner banner-{kind}"><span class="banner-ico">'
        f'{icons.get(kind, "i")}</span><div>{esc(message)}</div></div>',
        unsafe_allow_html=True,
    )


def flash(kind, message):
    st.session_state["_flash"] = (kind, message)


def show_flash():
    pending = st.session_state.pop("_flash", None)
    if pending:
        banner(*pending)


def empty_state(title, text, action=None, goto=None, sid=None):
    md(
        f"""
        <div class="empty">
            <div class="empty-icon">🎓</div>
            <h3>{esc(title)}</h3>
            <p>{esc(text)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if action and goto:
        _l, _m, _r = st.columns([1, 1.2, 1])
        with _m:
            if st.button(action, key=f"empty_{goto}_{sid or 'x'}", width="stretch"):
                go(goto, sid)


def student_rows(students):
    """Directory rows built from real widgets, so every row is clickable."""
    widths = [2.3, 0.8, 1.3, 0.7, 0.5]
    with st.container(key="dir"):
        with st.container(key="dirhead"):
            head = st.columns(widths, gap="small", vertical_alignment="center")
            for col, label in zip(head, ("Student", "ID", "Department", "Semester", "")):
                with col:
                    md(f'<div class="th">{esc(label)}</div>')

        for s in students:
            with st.container(key=f"trow_{s.student_id}"):
                cells = st.columns(widths, gap="small", vertical_alignment="center")
                with cells[0]:
                    md(
                        f'<div class="who">{avatar(s.name, 34)}'
                        f'<span class="who-text">'
                        f'<span class="who-name">{esc(s.name)}</span>'
                        f'<span class="who-mail">{esc(s.email)}</span>'
                        f"</span></div>"
                    )
                with cells[1]:
                    md(f'<span class="mono">#{s.student_id}</span>')
                with cells[2]:
                    md(f'<span class="chip">{esc(s.department)}</span>')
                with cells[3]:
                    md(f'<span class="pill">Sem {s.semester}</span>')
                with cells[4]:
                    if st.button("Open", key=f"open_{s.student_id}", width="stretch"):
                        go("profile", s.student_id)


def department_donut(counts, total):
    palette = ["#6366f1", "#14b8a6", "#f59e0b", "#ec4899", "#8b5cf6", "#0ea5e9", "#22c55e"]
    items = counts.most_common()
    stops = []
    acc = 0
    for i, (_, count) in enumerate(items):
        start = acc / total * 100
        acc += count
        end = acc / total * 100
        stops.append(f"{palette[i % len(palette)]} {start:.2f}% {end:.2f}%")

    legend = "".join(
        f'<div class="legend-row"><span class="dot" style="background:{palette[i % len(palette)]}"></span>'
        f'<span class="legend-name">{esc(name)}</span>'
        f'<span class="legend-val">{count}</span></div>'
        for i, (name, count) in enumerate(items)
    )

    md(
        f"""
        <div class="panel">
            <div class="panel-head">
                <h3>Department mix</h3>
                <span class="muted-small">{len(items)} departments</span>
            </div>
            <div class="donut-wrap">
                <div class="donut" style="background: conic-gradient({', '.join(stops)});">
                    <div class="donut-hole">
                        <span class="donut-num">{total}</span>
                        <span class="donut-cap">students</span>
                    </div>
                </div>
                <div class="legend">{legend}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def semester_bars(counts):
    top = max(counts.values()) if counts else 1
    rows = "".join(
        f"""
        <div class="bar-row">
            <span class="bar-label">Semester {sem}</span>
            <span class="bar-track"><span class="bar-fill" style="width:{count / top * 100:.0f}%"></span></span>
            <span class="bar-count">{count}</span>
        </div>
        """
        for sem, count in sorted(counts.items())
    )

    md(
        f"""
        <div class="panel">
            <div class="panel-head">
                <h3>Semester spread</h3>
                <span class="muted-small">active cohorts</span>
            </div>
            <div class="bars">{rows}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_header(eyebrow, title, subtitle, aside=""):
    md(
        f"""
        <div class="hero">
            <div class="hero-copy">
                <span class="eyebrow">{esc(eyebrow)}</span>
                <h1>{esc(title)}</h1>
                <p>{esc(subtitle)}</p>
            </div>
            <div class="hero-aside">{aside}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    show_flash()


def metric(icon, label, value, hint):
    md(
        f"""
        <div class="metric">
            <div class="metric-top">
                <span class="metric-ico">{icon}</span>
                <span class="metric-label">{esc(label)}</span>
            </div>
            <div class="metric-value">{esc(value)}</div>
            <div class="metric-hint">{esc(hint)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def nav_button(label, page, key=None, sid=None):
    if st.button(label, key=key or f"nav_{page}_{sid or 'x'}"):
        go(page, sid)


def parse_int(text):
    try:
        return int(str(text).strip())
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# THEME + CSS
# ---------------------------------------------------------------------------

if "theme" not in st.session_state:
    st.session_state.theme = "Light"

dark = st.session_state.theme == "Dark"

if dark:
    T = {
        "bg": "#080e1a",
        "glow1": "rgba(99,102,241,0.16)",
        "glow2": "rgba(20,184,166,0.10)",
        "surface": "#101a2b",
        "surface2": "#152137",
        "ink": "#e8eefb",
        "muted": "#93a4bf",
        "line": "#233149",
        "brand": "#8b8cf8",
        "brand-ink": "#c7c8ff",
        "field": "#0c1526",
        "sidebar1": "#080e1a",
        "sidebar2": "#0b1424",
        "shadow": "0 18px 40px rgba(0,0,0,0.45)",
        "danger": "#fb7185",
        "danger-bg": "rgba(251,113,133,0.10)",
        "ok": "#34d399",
        "ok-bg": "rgba(52,211,153,0.10)",
        "warn": "#fbbf24",
        "warn-bg": "rgba(251,191,36,0.10)",
        "hero": "linear-gradient(120deg, #1b1f4b 0%, #252766 45%, #164e63 100%)",
        "chip-bg": "rgba(139,140,248,0.14)",
        "chip-ink": "#c7c8ff",
    }
else:
    T = {
        "bg": "#eef2f9",
        "glow1": "rgba(99,102,241,0.10)",
        "glow2": "rgba(20,184,166,0.08)",
        "surface": "#ffffff",
        "surface2": "#f8fafd",
        "ink": "#0d1526",
        "muted": "#64748b",
        "line": "#e2e8f2",
        "brand": "#4f46e5",
        "brand-ink": "#4338ca",
        "field": "#ffffff",
        "sidebar1": "#111c31",
        "sidebar2": "#0a1322",
        "shadow": "0 14px 34px rgba(15,23,42,0.07)",
        "danger": "#e11d48",
        "danger-bg": "#fff1f4",
        "ok": "#059669",
        "ok-bg": "#ecfdf5",
        "warn": "#b45309",
        "warn-bg": "#fffbeb",
        "hero": "linear-gradient(120deg, #1b1f4b 0%, #2b2d74 45%, #0f5c6b 100%)",
        "chip-bg": "#eef2ff",
        "chip-ink": "#4338ca",
    }

CSS = """
<style>
*, *::before, *::after { box-sizing: border-box; }

html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: @bg@;
    color: @ink@;
    font-family: 'Inter', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
}

[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background:
        radial-gradient(900px 480px at 12% -12%, @glow1@, transparent 62%),
        radial-gradient(760px 420px at 102% -6%, @glow2@, transparent 58%);
}

header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }

[data-testid="stMainBlockContainer"], .block-container {
    padding: 2rem 2.6rem 3.5rem;
    max-width: 1360px;
}

h1, h2, h3, h4 { color: @ink@ !important; letter-spacing: -0.02em; font-family: 'Inter', 'Segoe UI', sans-serif !important; }
p, label, span { color: @ink@; }

/* ---------------- sidebar ---------------- */

[data-testid="stSidebar"] {
    background: linear-gradient(185deg, @sidebar1@ 0%, @sidebar2@ 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}
[data-testid="stSidebarContent"] { padding: 1.4rem 1.05rem 2rem; }
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span { color: #dbe4f5; }

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 2px 4px 20px;
}
.brand-mark {
    width: 42px; height: 42px;
    border-radius: 13px;
    display: grid; place-items: center;
    font-size: 20px;
    background: linear-gradient(135deg, #6366f1, #8b5cf6 55%, #14b8a6);
    box-shadow: 0 10px 22px rgba(99,102,241,0.35);
}
.brand-name { font-size: 16px; font-weight: 700; color: #ffffff; line-height: 1.2; }
.brand-sub { font-size: 10px; letter-spacing: 0.16em; color: #8fa1c0; text-transform: uppercase; }

.side-label {
    font-size: 10px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #7488ab;
    padding: 0 6px 8px;
    font-weight: 600;
}

/* nav radio -> pills */
.st-key-nav [data-testid="stRadioGroup"] {
    flex-direction: column;
    gap: 3px;
}
.st-key-nav [data-testid="stRadioGroup"] > div { width: 100%; }
.st-key-nav [data-testid="stRadioOption"] {
    width: 100%;
    padding: 9px 12px;
    border-radius: 11px;
    transition: background 0.16s ease, color 0.16s ease;
    cursor: pointer;
}
.st-key-nav [data-testid="stRadioOption"] > div > div:first-child { display: none; }
.st-key-nav [data-testid="stRadioOption"] p {
    font-size: 13.5px;
    font-weight: 500;
    color: #b7c5dd !important;
}
.st-key-nav [data-testid="stRadioOption"]:hover { background: rgba(255,255,255,0.06); }
.st-key-nav [data-testid="stRadioOption"]:hover p { color: #ffffff !important; }
.st-key-nav [data-testid="stRadioOption"][data-selected="true"] {
    background: linear-gradient(100deg, rgba(99,102,241,0.30), rgba(20,184,166,0.16));
    box-shadow: inset 0 0 0 1px rgba(129,140,248,0.38);
}
.st-key-nav [data-testid="stRadioOption"][data-selected="true"] p {
    color: #ffffff !important;
    font-weight: 600;
}

/* theme switch */
.st-key-appearance [data-testid="stRadioGroup"] { gap: 6px; }
.st-key-appearance [data-testid="stRadioGroup"] > div { flex: 1; }
.st-key-appearance [data-testid="stRadioOption"] {
    justify-content: center;
    padding: 7px 8px;
    border-radius: 9px;
    border: 1px solid rgba(255,255,255,0.14);
    background: rgba(255,255,255,0.03);
}
.st-key-appearance [data-testid="stRadioOption"] > div > div:first-child { display: none; }
.st-key-appearance [data-testid="stRadioOption"] p { font-size: 12px; color: #b7c5dd !important; }
.st-key-appearance [data-testid="stRadioOption"][data-selected="true"] {
    background: rgba(255,255,255,0.14);
    border-color: rgba(255,255,255,0.35);
}
.st-key-appearance [data-testid="stRadioOption"][data-selected="true"] p { color: #ffffff !important; }

.side-foot {
    margin-top: 26px;
    padding: 14px;
    border-radius: 13px;
    background: rgba(255,255,255,0.045);
    border: 1px solid rgba(255,255,255,0.07);
    font-size: 11.5px;
    line-height: 1.7;
    color: #93a6c4;
}
.side-foot b { color: #dbe4f5; font-weight: 600; }

[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.08); }

/* ---------------- hero ---------------- */

.hero {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 26px;
    background: @hero@;
    border-radius: 22px;
    padding: 30px 34px;
    margin-bottom: 22px;
    overflow: hidden;
    box-shadow: 0 22px 44px rgba(23,28,80,0.20);
}
.hero::after {
    content: "";
    position: absolute;
    width: 340px; height: 340px;
    right: -90px; top: -160px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.16), transparent 68%);
}
.hero-copy { position: relative; z-index: 1; max-width: 640px; }
.eyebrow {
    display: inline-block;
    font-size: 10px;
    letter-spacing: 0.20em;
    text-transform: uppercase;
    font-weight: 600;
    color: #c9d4ff;
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.16);
    padding: 5px 10px;
    border-radius: 999px;
    margin-bottom: 12px;
}
.hero h1 {
    color: #ffffff !important;
    font-size: 30px;
    line-height: 1.15;
    margin: 0 0 7px;
    font-weight: 700;
}
.hero h1 span { color: inherit !important; }
.hero p {
    color: #c9d6ea !important;
    font-size: 13.5px;
    margin: 0;
}
.hero-aside { position: relative; z-index: 1; }

.hero-stat {
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 16px;
    padding: 14px 22px;
    text-align: right;
    backdrop-filter: blur(6px);
    min-width: 128px;
}
.hero-stat b { display: block; font-size: 26px; color: #ffffff; line-height: 1.1; font-weight: 700; }
.hero-stat span { font-size: 10.5px; letter-spacing: 0.14em; text-transform: uppercase; color: #c2d0e6; }

/* ---------------- metrics ---------------- */

.metric {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 18px;
    padding: 19px 20px 17px;
    box-shadow: @shadow@;
    height: 100%;
    transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.metric:hover { transform: translateY(-2px); }
.metric-top { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
.metric-ico {
    width: 32px; height: 32px;
    border-radius: 10px;
    display: grid; place-items: center;
    background: @chip-bg@;
    color: @chip-ink@;
    font-size: 15px;
}
.metric-label { font-size: 12px; font-weight: 500; color: @muted@ !important; letter-spacing: 0.01em; }
.metric-value { font-size: 30px; font-weight: 700; line-height: 1; letter-spacing: -0.03em; }
.metric-hint { font-size: 11.5px; color: @muted@; margin-top: 7px; }

/* ---------------- panels ---------------- */

.panel {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 18px;
    padding: 20px 22px 22px;
    box-shadow: @shadow@;
    height: 100%;
    min-height: 268px;
}
.panel-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 18px;
}
.panel-head h3 { font-size: 14.5px; margin: 0; font-weight: 600; }
.muted-small { font-size: 11.5px; color: @muted@; }

.donut-wrap { display: flex; align-items: center; gap: 26px; flex-wrap: wrap; }
.donut {
    width: 132px; height: 132px;
    border-radius: 50%;
    position: relative;
    flex: 0 0 auto;
}
.donut-hole {
    position: absolute;
    inset: 17px;
    border-radius: 50%;
    background: @surface@;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 1px solid @line@;
}
.donut-num { font-size: 26px; font-weight: 700; line-height: 1; }
.donut-cap { font-size: 10px; letter-spacing: 0.12em; text-transform: uppercase; color: @muted@; margin-top: 4px; }

.legend { flex: 1; min-width: 150px; display: flex; flex-direction: column; gap: 9px; }
.legend-row { display: flex; align-items: center; gap: 9px; font-size: 12.5px; }
.dot { width: 8px; height: 8px; border-radius: 3px; flex: 0 0 auto; }
.legend-name { flex: 1; color: @ink@; }
.legend-val { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: @muted@; }

.bars { display: flex; flex-direction: column; gap: 13px; margin-top: 4px; }
.bar-row { display: flex; align-items: center; gap: 12px; }
.bar-label { font-size: 12px; color: @muted@; width: 88px; flex: 0 0 auto; }
.bar-track { flex: 1; height: 8px; border-radius: 99px; background: @surface2@; border: 1px solid @line@; overflow: hidden; }
.bar-fill { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, #6366f1, #14b8a6); }
.bar-count { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: @muted@; width: 18px; text-align: right; }

/* ---------------- table ---------------- */

.table {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 18px;
    overflow: hidden;
    box-shadow: @shadow@;
}
.thead, .rrow {
    display: grid;
    grid-template-columns: minmax(220px, 1.6fr) 92px minmax(160px, 1fr) 100px;
    align-items: center;
    gap: 14px;
    padding: 12px 20px;
}
.thead {
    background: @surface2@;
    border-bottom: 1px solid @line@;
    font-size: 10px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: @muted@;
    font-weight: 600;
    padding-top: 11px;
    padding-bottom: 11px;
}
.rrow {
    border-bottom: 1px solid @line@;
    text-decoration: none !important;
    color: @ink@ !important;
    transition: background 0.14s ease;
}
.rrow:last-child { border-bottom: none; }
.rrow:hover { background: @surface2@; }
.rcell { min-width: 0; font-size: 13px; display: flex; align-items: center; gap: 8px; }
.rcell.mono { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: @muted@; }
.who { display: flex; align-items: center; gap: 11px; min-width: 0; }
.who-text { display: flex; flex-direction: column; min-width: 0; }
.who-name { font-weight: 600; font-size: 13.5px; color: @ink@; }
.who-mail { font-size: 11px; color: @muted@; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.avatar {
    display: inline-grid;
    place-items: center;
    border-radius: 12px;
    font-weight: 700;
    flex: 0 0 auto;
    letter-spacing: 0.02em;
}
.chip {
    display: inline-block;
    background: @chip-bg@;
    color: @chip-ink@;
    border-radius: 999px;
    padding: 4px 11px;
    font-size: 11.5px;
    font-weight: 500;
    white-space: nowrap;
}
.pill {
    display: inline-block;
    background: @surface2@;
    border: 1px solid @line@;
    color: @muted@;
    border-radius: 999px;
    padding: 3px 10px;
    font-size: 11px;
    font-family: 'JetBrains Mono', monospace;
}

/* ---------------- forms / widgets ---------------- */

.st-key-card, .st-key-card-alt {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 18px;
    padding: 26px 26px 22px;
    box-shadow: @shadow@;
}
.st-key-card-alt {
    background: linear-gradient(180deg, @surface@, @surface2@);
}

.section-title {
    display: flex; align-items: center; gap: 10px;
    margin: 2px 0 16px;
}
.section-title span.num {
    width: 22px; height: 22px;
    border-radius: 7px;
    display: grid; place-items: center;
    background: @chip-bg@;
    color: @chip-ink@;
    font-size: 11px;
    font-weight: 700;
}
.section-title h3 { font-size: 14px; margin: 0; font-weight: 600; }

[data-testid="stWidgetLabel"] p {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: @muted@ !important;
    letter-spacing: 0.01em;
}
[data-testid="stWidgetLabel"] { margin-bottom: 5px !important; }

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {
    background: @field@ !important;
    color: @ink@ !important;
    border-radius: 11px !important;
    border: 1px solid @line@ !important;
    font-size: 13.5px !important;
    padding: 10px 13px !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stTextInput"] input::placeholder { color: @muted@ !important; opacity: 0.75; }
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: @brand@ !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.14) !important;
}

[data-testid="stCheckbox"] label p { font-size: 12.5px !important; color: @muted@ !important; }

.stButton button, [data-testid="stButton"] button, [data-testid="stFormSubmitButton"] button {
    border-radius: 11px;
    border: 1px solid transparent;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    background: linear-gradient(120deg, #4f46e5, #6366f1 55%, #0ea5a4);
    color: #ffffff;
    box-shadow: 0 8px 20px rgba(79,70,229,0.22);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.stButton button:hover, [data-testid="stButton"] button:hover, [data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-1px);
    box-shadow: 0 12px 24px rgba(79,70,229,0.3);
    color: #ffffff;
}
/* keep button label text in step with the button's own colour */
.stButton button *, [data-testid="stButton"] button *,
[data-testid="stFormSubmitButton"] button * { color: inherit !important; }
.st-key-ghost button {
    background: @surface2@ !important;
    color: @ink@ !important;
    border: 1px solid @line@ !important;
    box-shadow: none !important;
}
.st-key-danger button {
    background: linear-gradient(120deg, #e11d48, #f43f5e) !important;
    box-shadow: 0 8px 20px rgba(225,29,72,0.24) !important;
}

/* ---------------- links / buttons ---------------- */

a.linkbtn {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: linear-gradient(120deg, #4f46e5, #6366f1 55%, #0ea5a4);
    color: #ffffff !important;
    text-decoration: none !important;
    padding: 9px 17px;
    border-radius: 11px;
    font-size: 12.5px;
    font-weight: 600;
    box-shadow: 0 8px 20px rgba(79,70,229,0.22);
}
a.linkbtn.ghost {
    background: @surface@;
    color: @ink@ !important;
    border: 1px solid @line@;
    box-shadow: none;
}
a.linkbtn:hover { filter: brightness(1.05); }

.action-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.action {
    display: block;
    text-decoration: none !important;
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 16px;
    padding: 18px 18px 16px;
    color: @ink@ !important;
    box-shadow: @shadow@;
    transition: transform 0.16s ease, border-color 0.16s ease;
}
.action:hover { transform: translateY(-2px); border-color: @brand@; }
.action-ico {
    width: 34px; height: 34px;
    border-radius: 10px;
    display: grid; place-items: center;
    background: @chip-bg@;
    color: @chip-ink@;
    font-size: 16px;
    margin-bottom: 12px;
}
.action h4 { font-size: 13.5px; margin: 0 0 4px; font-weight: 600; }
.action p { font-size: 11.5px; color: @muted@ !important; margin: 0; }

/* ---------------- banners / empty ---------------- */

.banner {
    display: flex;
    align-items: center;
    gap: 11px;
    padding: 12px 16px;
    border-radius: 12px;
    font-size: 12.5px;
    font-weight: 500;
    margin: 4px 0 14px;
    border: 1px solid transparent;
}
.banner-ico {
    width: 20px; height: 20px;
    border-radius: 50%;
    display: grid; place-items: center;
    font-size: 11px;
    font-weight: 700;
    flex: 0 0 auto;
}
.banner-ok { background: @ok-bg@; border-color: rgba(5,150,105,0.22); color: @ok@; }
.banner-ok .banner-ico { background: rgba(5,150,105,0.15); color: @ok@; }
.banner-err { background: @danger-bg@; border-color: rgba(225,29,72,0.22); color: @danger@; }
.banner-err .banner-ico { background: rgba(225,29,72,0.14); color: @danger@; }
.banner-warn { background: @warn-bg@; border-color: rgba(180,83,9,0.20); color: @warn@; }
.banner-warn .banner-ico { background: rgba(180,83,9,0.13); color: @warn@; }
.banner-info { background: @chip-bg@; border-color: rgba(99,102,241,0.22); color: @chip-ink@; }

.empty {
    background: @surface@;
    border: 1px dashed @line@;
    border-radius: 18px;
    padding: 52px 24px;
    text-align: center;
}
.empty-icon {
    width: 54px; height: 54px;
    border-radius: 16px;
    margin: 0 auto 16px;
    display: grid; place-items: center;
    font-size: 22px;
    background: @chip-bg@;
}
.empty h3 { font-size: 15px; margin: 0 0 6px; }
.empty p { font-size: 12.5px; color: @muted@ !important; margin: 0 auto 16px; max-width: 380px; }

/* ---------------- profile ---------------- */

.profile {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 20px;
    overflow: hidden;
    box-shadow: @shadow@;
    margin-bottom: 18px;
}
.profile-band {
    height: 84px;
    background: @hero@;
    position: relative;
}
.profile-body { padding: 0 28px 26px; margin-top: -14px; position: relative; }
.profile-head { display: flex; align-items: flex-end; gap: 18px; flex-wrap: wrap; }
.profile-avatar {
    width: 78px; height: 78px;
    border-radius: 22px;
    display: grid; place-items: center;
    font-size: 26px;
    font-weight: 700;
    background: @surface@;
    border: 4px solid @surface@;
    box-shadow: 0 8px 20px rgba(15,23,42,0.16);
}
.profile-id { padding-bottom: 6px; }
.profile-id h2 { font-size: 22px; margin: 0 0 4px !important; padding: 0 !important; font-weight: 700; line-height: 1.25; }
.profile-id .meta { font-size: 12px; color: @muted@; font-family: 'JetBrains Mono', monospace; }
.profile-tags { margin-left: auto; display: flex; gap: 8px; padding-bottom: 8px; flex-wrap: wrap; }

.info-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.info {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 16px;
    padding: 17px 18px;
    box-shadow: @shadow@;
}
.info-label {
    font-size: 10px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: @muted@;
    font-weight: 600;
    margin-bottom: 8px;
}
.info-value { font-size: 14px; font-weight: 600; word-break: break-word; }
.info-sub { font-size: 11.5px; color: @muted@; margin-top: 4px; }

.progress { height: 7px; border-radius: 99px; background: @surface2@; border: 1px solid @line@; overflow: hidden; margin-top: 12px; }
.progress > span { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, #6366f1, #14b8a6); }

.footer {
    text-align: center;
    color: @muted@;
    font-size: 11px;
    padding: 34px 0 8px;
    letter-spacing: 0.02em;
}

/* filter chips */
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
.chips a {
    text-decoration: none !important;
    font-size: 12px;
    padding: 6px 13px;
    border-radius: 999px;
    border: 1px solid @line@;
    background: @surface@;
    color: @muted@ !important;
    font-weight: 500;
}
.chips a:hover { border-color: @brand@; color: @ink@ !important; }
.chips a.on {
    background: @chip-bg@;
    border-color: transparent;
    color: @chip-ink@ !important;
    font-weight: 600;
}

/* widget-built directory */

.st-key-dir {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 18px;
    overflow: hidden;
    box-shadow: @shadow@;
}
.st-key-dir [data-testid="stVerticalBlock"] { gap: 0; }
.st-key-dirhead {
    background: @surface2@;
    border-bottom: 1px solid @line@;
    padding: 9px 20px;
}
[class*="st-key-trow_"] {
    border-bottom: 1px solid @line@;
    padding: 8px 20px;
    transition: background 0.14s ease;
}
[class*="st-key-trow_"]:hover { background: @surface2@; }
.st-key-dir p { margin: 0 !important; }
.th {
    font-size: 10px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: @muted@;
    font-weight: 600;
}
.mono { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: @muted@; }
[class*="st-key-trow_"] .stButton button {
    background: transparent !important;
    color: @ink@ !important;
    border: 1px solid @line@ !important;
    border-radius: 9px !important;
    box-shadow: none !important;
    padding: 5px 10px !important;
    font-size: 11.5px !important;
}
[class*="st-key-trow_"] .stButton button:hover {
    border-color: @brand@ !important;
    color: @brand-ink@ !important;
}

/* quick action cards */

[class*="st-key-qcard_"] {
    background: @surface@;
    border: 1px solid @line@;
    border-radius: 16px;
    padding: 18px 18px 16px;
    box-shadow: @shadow@;
    height: 100%;
}
[class*="st-key-qcard_"] h4 { font-size: 13.5px; margin: 0 0 4px; font-weight: 600; }
[class*="st-key-qcard_"] p { font-size: 11.5px; color: @muted@ !important; margin: 0 0 12px; min-height: 32px; }
[class*="st-key-qcard_"] .stButton button {
    background: @surface2@ !important;
    color: @ink@ !important;
    border: 1px solid @line@ !important;
    box-shadow: none !important;
}

/* department filter pills */

.st-key-dept [data-testid="stButtonGroup"] {
    flex-wrap: wrap;
    gap: 8px;
}
.st-key-dept [data-testid="stButtonGroup"] button {
    background: @surface@ !important;
    color: @muted@ !important;
    border: 1px solid @line@ !important;
    border-radius: 999px !important;
    padding: 6px 13px !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    min-height: 0 !important;
}
.st-key-dept [data-testid="stButtonGroup"] button:hover {
    border-color: @brand@ !important;
    color: @ink@ !important;
}
.st-key-dept [data-testid="stButtonGroup"] button[data-selected="true"] {
    background: linear-gradient(135deg, #4f46e5, #4338ca) !important;
    border-color: transparent !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    box-shadow: 0 6px 14px rgba(79, 70, 229, 0.28) !important;
}
.st-key-dept [data-testid="stButtonGroup"] button[data-selected="true"] * { color: #ffffff !important; }

@media (max-width: 1150px) {
    .thead, .rrow { grid-template-columns: minmax(180px, 1.5fr) 80px minmax(120px, 1fr); }
    .thead span:nth-child(4), .rrow .rcell:nth-child(4) { display: none; }
    .action-grid, .info-grid { grid-template-columns: 1fr 1fr; }
}
</style>
"""

for _key, _value in T.items():
    CSS = CSS.replace(f"@{_key}@", _value)

md(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------------

PAGES = [
    ("dashboard", "Dashboard", "🏠"),
    ("add", "Add Student", "➕"),
    ("students", "View Students", "📋"),
    ("search", "Search Student", "🔍"),
    ("update", "Update Student", "✏️"),
    ("delete", "Delete Student", "🗑️"),
    ("profile", "Student Profile", "👤"),
]
SLUGS = [slug for slug, _, _ in PAGES]
ICONS = {name: icon for _, name, icon in PAGES}
BY_SLUG = {slug: name for slug, name, _ in PAGES}
SLUG_BY_NAME = {name: slug for slug, name, _ in PAGES}

qp = st.query_params

# ---------------------------------------------------------------------------
# STATE / NAVIGATION
# ---------------------------------------------------------------------------
# Page selection lives in session_state so that every button can move between
# pages reliably. Query parameters are only read once to support deep links.

if "page" not in st.session_state:
    _qp_page = str(qp.get("page", "dashboard"))
    st.session_state.page = _qp_page if _qp_page in SLUGS else "dashboard"

if "sid" not in st.session_state:
    st.session_state.sid = str(qp.get("sid", ""))

if "dept" not in st.session_state:
    st.session_state.dept = str(qp.get("dept", "All"))

if "nav_radio" not in st.session_state:
    st.session_state["nav_radio"] = BY_SLUG[st.session_state.page]


def go(page, sid=None):
    """Navigate to another page (applied at the start of the next rerun)."""
    st.session_state["_goto"] = (page, "" if sid is None else str(sid))
    st.rerun()


def _apply_goto():
    pending = st.session_state.pop("_goto", None)
    if not pending:
        return
    page, sid = pending
    if page not in SLUGS:
        page = "dashboard"
    st.session_state.page = page
    # set the radio value before the widget is instantiated
    st.session_state["nav_radio"] = BY_SLUG[page]
    if sid:
        st.session_state.sid = sid
    elif page != "profile":
        st.session_state.sid = ""
    if page == "update":
        # force the update form to reload the requested record
        st.session_state.pop("edit_record", None)
        st.session_state.pop("edit_loaded_for", None)
    st.query_params["page"] = page
    if page == "profile" and st.session_state.sid:
        st.query_params["sid"] = str(st.session_state.sid)
    else:
        try:
            st.query_params.pop("sid", None)
        except Exception:
            pass


if "nav_radio" not in st.session_state:
    st.session_state["nav_radio"] = BY_SLUG[st.session_state.page]

_apply_goto()

with st.sidebar:
    md(
        """
        <div class="brand">
            <div class="brand-mark">🎓</div>
            <div>
                <div class="brand-name">UniPortal</div>
                <div class="brand-sub">Student ERP</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    md('<div class="side-label">Workspace</div>', unsafe_allow_html=True)

    with st.container(key="nav"):
        selected = st.radio(
            "Navigation",
            list(SLUG_BY_NAME.keys()),
            format_func=lambda name: f"{ICONS[name]}   {name}",
            label_visibility="collapsed",
            key="nav_radio",
        )

    chosen_slug = SLUG_BY_NAME[selected]
    if chosen_slug != st.session_state.page:
        st.session_state.page = chosen_slug
        st.session_state.sid = ""
        if chosen_slug == "update":
            # a fresh visit to the editor always starts with the lookup step
            st.session_state.pop("edit_record", None)
            st.session_state.pop("edit_loaded_for", None)
        st.query_params["page"] = chosen_slug
        try:
            st.query_params.pop("sid", None)
        except Exception:
            pass

    md('<div class="side-label" style="margin-top:18px;">Appearance</div>', unsafe_allow_html=True)

    with st.container(key="appearance"):
        theme_choice = st.radio(
            "Appearance",
            ["☀  Light", "☾  Dark"],
            index=0 if st.session_state.theme == "Light" else 1,
            horizontal=True,
            label_visibility="collapsed",
            key="theme_radio",
        )

    new_theme = "Light" if "Light" in theme_choice else "Dark"
    if new_theme != st.session_state.theme:
        st.session_state.theme = new_theme
        st.rerun()

    md(
        """
        <div class="side-foot">
            <b>Student Management Module</b><br>
            University ERP System<br>
            Academic Session 2026&ndash;27
        </div>
        """,
        unsafe_allow_html=True,
    )

current_slug = st.session_state.page
if current_slug not in SLUGS:
    current_slug = "dashboard"
    st.session_state.page = "dashboard"
current_page = BY_SLUG[current_slug]

students = view_students()
total = len(students)
department_counts = Counter(s.department for s in students)
semester_counts = Counter(s.semester for s in students)

# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------

if current_slug == "dashboard":
    page_header(
        "Student Management Module",
        "Student Dashboard",
        "A clear view of every learner on record, updated in real time.",
        aside=f'<div class="hero-stat"><b>{total}</b><span>students on record</span></div>',
    )

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        metric("👥", "Total Students", total, "All registered records")
    with c2:
        metric("🏢", "Departments", len(department_counts), "Academic faculties represented")
    with c3:
        metric("📚", "Active Semesters", len(semester_counts), "Cohorts currently running")
    with c4:
        top = department_counts.most_common(1)
        metric(
            "🏆",
            "Largest Department",
            top[0][1] if top else "—",
            top[0][0] if top else "No records yet",
        )

    st.write("")
    left, right = st.columns([1.35, 1], gap="medium")
    with left:
        if department_counts:
            department_donut(department_counts, total)
        else:
            empty_state("No distribution yet", "Register students to see how they are spread across departments.")
    with right:
        if semester_counts:
            semester_bars(semester_counts)
        else:
            empty_state("No semesters yet", "Semester activity appears once students are registered.")

    st.write("")
    head_l, head_r = st.columns([3, 1])
    with head_l:
        md(
            '<h3 style="font-size:15px;margin:6px 0 12px;">Recently registered</h3>',
            unsafe_allow_html=True,
        )
    with head_r:
        if st.button("Open directory →", key="dash_open_dir", width="stretch"):
            go("students")

    if students:
        student_rows(students[-5:][::-1])
    else:
        empty_state(
            "The registry is empty",
            "Add your first student to start building the academic record.",
            "Register a student",
            "add",
        )

    st.write("")
    _q1, _q2, _q3 = st.columns(3, gap="medium")
    _quick = [
        (_q1, "➕", "Register a student", "Create a new academic record in seconds.", "add"),
        (_q2, "🔍", "Find a student", "Look up records by ID or full name.", "search"),
        (_q3, "👤", "Open a profile", "Review a student's complete details.", "profile"),
    ]
    for _col, _icon, _title, _note, _page in _quick:
        with _col:
            with st.container(key=f"qcard_{_page}"):
                md(
                    f'<div class="action-ico">{_icon}</div><h4>{esc(_title)}</h4>'
                    f"<p>{esc(_note)}</p>"
                )
                if st.button("Open", key=f"qa_btn_{_page}", width="stretch"):
                    go(_page)

# ---------------------------------------------------------------------------
# ADD STUDENT
# ---------------------------------------------------------------------------

elif current_slug == "add":
    if st.session_state.pop("_reset_add_form", False):
        for _k in ("a_id", "a_name", "a_email", "a_dept", "a_sem"):
            st.session_state[_k] = ""

    page_header(
        "New admission",
        "Register New Student",
        "Add a student and create their academic record. All fields are required.",
        aside=f'<div class="hero-stat"><b>{total}</b><span>current records</span></div>',
    )

    form_col, tip_col = st.columns([1.55, 1], gap="medium")

    with form_col:
        with st.container(key="card"):
            md(
                '<div class="section-title"><span class="num">01</span><h3>Student information</h3></div>',
                unsafe_allow_html=True,
            )
            with st.form("add_form", border=False):
                a1, a2 = st.columns(2, gap="medium")
                with a1:
                    student_id_txt = st.text_input(
                        "Student ID", placeholder="e.g. 1001", key="a_id"
                    )
                    name = st.text_input("Full name", placeholder="e.g. Ayesha Khan", key="a_name")
                with a2:
                    email = st.text_input("Email address", placeholder="name@university.edu", key="a_email")
                    department = st.text_input("Department", placeholder="e.g. Computer Science", key="a_dept")

                semester_txt = st.text_input("Semester", placeholder="e.g. 6", key="a_sem")

                st.write("")
                submitted = st.form_submit_button("Register student", width="stretch")

            if submitted:
                sid = parse_int(student_id_txt)
                sem = parse_int(semester_txt)
                if sid is None or sem is None:
                    banner("err", "Student ID and semester must be whole numbers.")
                else:
                    ok, message = add_student(sid, name, email, department, sem)
                    if ok:
                        flash("ok", message)
                        st.session_state["_reset_add_form"] = True
                        st.rerun()
                    else:
                        banner("err", message)

    with tip_col:
        with st.container(key="card-alt"):
            md(
                """
                <div class="section-title"><span class="num">i</span><h3>Before you register</h3></div>
                <p style="font-size:12.5px;color:@muted@;line-height:1.75;margin:0 0 14px;">
                    Each student ID must be unique. Duplicate IDs are rejected by the registry.
                </p>
                <div class="legend-row" style="margin-bottom:9px;font-size:12px;">
                    <span class="dot" style="background:#6366f1;"></span>
                    <span class="legend-name">ID: a positive whole number</span>
                </div>
                <div class="legend-row" style="margin-bottom:9px;font-size:12px;">
                    <span class="dot" style="background:#14b8a6;"></span>
                    <span class="legend-name">Email: must contain @ and a domain</span>
                </div>
                <div class="legend-row" style="font-size:12px;">
                    <span class="dot" style="background:#f59e0b;"></span>
                    <span class="legend-name">Semester: 1 and above</span>
                </div>
                """.replace("@muted@", T["muted"]),
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------------
# VIEW STUDENTS
# ---------------------------------------------------------------------------

elif current_slug == "students":
    page_header(
        "Registry",
        "Student Directory",
        f"All {total} registered student records in one place. Select a row to open a profile.",
        aside=f'<div class="hero-stat"><b>{len(department_counts)}</b><span>departments</span></div>',
    )

    _dept_options = ["All"] + sorted(department_counts)
    if st.session_state.get("dept") not in _dept_options:
        st.session_state.dept = "All"
    dept_filter = st.pills(
        "Filter by department",
        _dept_options,
        key="dept",
        label_visibility="collapsed",
    ) or "All"

    visible = [s for s in students if dept_filter == "All" or s.department == dept_filter]

    md(
        f'<p style="font-size:12px;color:{T["muted"]};margin:0 0 10px;">'
        f"Showing {len(visible)} of {total} records</p>",
        unsafe_allow_html=True,
    )

    if visible:
        student_rows(visible)
    else:
        empty_state(
            "No students in this department",
            "Try another department filter or register a new student.",
            "Register a student",
            "add",
        )

# ---------------------------------------------------------------------------
# SEARCH STUDENT
# ---------------------------------------------------------------------------

elif current_slug == "search":
    page_header(
        "Lookup",
        "Find a Student",
        "Search student records using an exact ID or a partial name.",
        aside=f'<div class="hero-stat"><b>{total}</b><span>searchable records</span></div>',
    )

    with st.container(key="searchrow"):
        sc1, sc2 = st.columns([4, 1], gap="small")
        with sc1:
            term = st.text_input(
                "Search",
                placeholder="Enter a student ID or full name…",
                label_visibility="collapsed",
                key="search_term",
            )
        with sc2:
            search_clicked = st.button("Search", width="stretch", key="search_btn")

    if search_clicked:
        if not str(term).strip():
            st.session_state.pop("search_ids", None)
            st.session_state.pop("search_query", None)
            banner("warn", "Please enter a student ID or name to search.")
        else:
            results = search_student(term)
            # keep the result set across reruns so the Open buttons stay wired
            st.session_state["search_ids"] = [s.student_id for s in results]
            st.session_state["search_query"] = str(term).strip()

    if "search_ids" in st.session_state:
        _query = st.session_state.get("search_query", "")
        _results = [
            profile
            for profile in (get_student_profile(i) for i in st.session_state["search_ids"])
            if profile
        ]
        if _results:
            banner("ok", f"{len(_results)} matching record(s) found.")
            student_rows(_results)
        else:
            empty_state(
                "No match found",
                f'Nothing in the registry matches "{_query}". Check the spelling or try a student ID.',
            )

# ---------------------------------------------------------------------------
# UPDATE STUDENT
# ---------------------------------------------------------------------------

elif current_slug == "update":
    page_header(
        "Maintenance",
        "Update Student Record",
        "Load a record first, then edit the personal and academic details.",
        aside=f'<div class="hero-stat"><b>{total}</b><span>records available</span></div>',
    )

    prefill = str(st.session_state.get("sid", ""))
    if "edit_record" not in st.session_state and prefill.isdigit():
        found = get_student_profile(int(prefill))
        if found:
            st.session_state.edit_record = found
            st.session_state.edit_loaded_for = None

    with st.container(key="searchrow"):
        lc1, lc2 = st.columns([4, 1], gap="small")
        with lc1:
            lookup = st.text_input(
                "Student ID",
                placeholder="Enter the student ID to load…",
                label_visibility="collapsed",
                key="u_lookup",
            )
        with lc2:
            load_clicked = st.button("Load record", width="stretch", key="load_btn", type="primary")

    if load_clicked:
        sid = parse_int(lookup)
        if sid is None:
            banner("warn", "Enter a numeric student ID.")
        else:
            found = get_student_profile(sid)
            if found:
                st.session_state.edit_record = found
                st.session_state.edit_loaded_for = None
            else:
                banner("err", "Student not found.")

    record = st.session_state.get("edit_record")

    if not record:
        empty_state(
            "No record loaded",
            "Enter a student ID above and load the record to begin editing.",
        )
    else:
        if st.session_state.get("edit_loaded_for") != record.student_id:
            st.session_state["u_name"] = record.name
            st.session_state["u_email"] = record.email
            st.session_state["u_dept"] = record.department
            st.session_state["u_sem"] = str(record.semester)
            st.session_state["edit_loaded_for"] = record.student_id

        with st.container(key="card"):
            md(
                f"""
                <div class="section-title">
                    <span class="num">02</span><h3>Editing record</h3>
                    <span class="chip" style="margin-left:auto;">#{record.student_id} · {esc(record.name)}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.form("update_form", border=False):
                u1, u2 = st.columns(2, gap="medium")
                with u1:
                    u_name = st.text_input("Full name", key="u_name")
                    u_email = st.text_input("Email address", key="u_email")
                with u2:
                    u_dept = st.text_input("Department", key="u_dept")
                    u_sem = st.text_input("Semester", key="u_sem")

                st.write("")
                save = st.form_submit_button("Save changes", width="stretch")

            if save:
                sem = parse_int(u_sem)
                if sem is None:
                    banner("err", "Semester must be a whole number.")
                else:
                    ok, message = update_student(record.student_id, u_name, u_email, u_dept, sem)
                    if ok:
                        banner("ok", message)
                        refreshed = get_student_profile(record.student_id)
                        if refreshed:
                            st.session_state.edit_record = refreshed
                    else:
                        banner("err", message)

# ---------------------------------------------------------------------------
# DELETE STUDENT
# ---------------------------------------------------------------------------

elif current_slug == "delete":
    if st.session_state.pop("_reset_delete_form", False):
        st.session_state["d_id"] = ""
        st.session_state["d_confirm"] = False

    page_header(
        "Caution",
        "Remove Student",
        "Permanently delete a student record from the registry.",
        aside=f'<div class="hero-stat"><b>{total}</b><span>records at risk</span></div>',
    )

    del_c1, del_c2 = st.columns([1.4, 1], gap="medium")

    with del_c1:
        with st.container(key="card"):
            md(
                '<div class="section-title"><span class="num">!</span><h3>Record removal</h3></div>',
                unsafe_allow_html=True,
            )
            del_id_txt = st.text_input("Student ID", placeholder="Enter the student ID", key="d_id")
            confirm = st.checkbox(
                "I understand this record will be permanently deleted.",
                key="d_confirm",
            )
            st.write("")
            delete_clicked = st.button("Delete student", width="stretch", key="danger", type="primary")

        if delete_clicked:
            sid = parse_int(del_id_txt)
            if sid is None:
                banner("warn", "Enter a numeric student ID.")
            elif not confirm:
                banner("warn", "Please tick the confirmation box before deleting.")
            else:
                ok, message = delete_student(sid)
                if ok:
                    flash("ok", message)
                    st.session_state["_reset_delete_form"] = True
                    st.rerun()
                else:
                    banner("err", message)

    with del_c2:
        with st.container(key="card-alt"):
            md(
                f"""
                <div class="section-title"><span class="num">i</span><h3>This cannot be undone</h3></div>
                <p style="font-size:12.5px;color:{T['muted']};line-height:1.8;margin:0 0 14px;">
                    Deleting a student erases their ID, name, email, department and semester
                    from the database. There is no archive or recovery step.
                </p>
                <p style="font-size:12.5px;color:{T['muted']};line-height:1.8;margin:0 0 14px;">
                    If you only need to correct details, use the update desk instead.
                </p>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Go to Update Student", key="del_to_update", width="stretch"):
                go("update")

# ---------------------------------------------------------------------------
# STUDENT PROFILE
# ---------------------------------------------------------------------------

elif current_slug == "profile":
    page_header(
        "Record",
        "Student Profile",
        "A single, complete view of one student's academic identity.",
        aside=f'<div class="hero-stat"><b>{total}</b><span>records on file</span></div>',
    )

    sid_param = str(st.session_state.get("sid", ""))

    if sid_param.isdigit():
        record = get_student_profile(int(sid_param))
        if not record:
            banner("warn", "No student exists with that ID.")
    else:
        record = None

    if record is None:
        with st.container(key="searchrow"):
            pc1, pc2 = st.columns([4, 1], gap="small")
            with pc1:
                lookup = st.text_input(
                    "Student ID",
                    placeholder="Enter a student ID to open their profile…",
                    label_visibility="collapsed",
                    key="p_id",
                )
            with pc2:
                open_clicked = st.button("Open profile", width="stretch", key="open_btn")

        if open_clicked:
            sid = parse_int(lookup)
            if sid is None:
                banner("warn", "Enter a numeric student ID.")
            else:
                go("profile", sid)
    else:
        bg, fg = AVATAR_COLORS[sum(ord(c) for c in record.name) % len(AVATAR_COLORS)]
        md(
            f"""
            <div class="profile">
                <div class="profile-band"></div>
                <div class="profile-body">
                    <div class="profile-head">
                        <div class="profile-avatar" style="color:{fg};">{esc(initials(record.name))}</div>
                        <div class="profile-id">
                            <h2>{esc(record.name)}</h2>
                            <span class="meta">STUDENT ID #{record.student_id}</span>
                        </div>
                        <div class="profile-tags">
                            <span class="chip">{esc(record.department)}</span>
                            <span class="pill">Semester {record.semester}</span>
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        g1, g2, g3 = st.columns(3, gap="medium")
        with g1:
            md(
                f"""
                <div class="info">
                    <div class="info-label">Email address</div>
                    <div class="info-value">{esc(record.email)}</div>
                    <div class="info-sub">Primary contact on record</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with g2:
            md(
                f"""
                <div class="info">
                    <div class="info-label">Department</div>
                    <div class="info-value">{esc(record.department)}</div>
                    <div class="info-sub">Faculty of enrolment</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with g3:
            progress = max(0, min(100, int(record.semester / 8 * 100)))
            md(
                f"""
                <div class="info">
                    <div class="info-label">Semester</div>
                    <div class="info-value">{record.semester} of 8</div>
                    <div class="info-sub">{progress}% of the degree completed</div>
                    <div class="progress"><span style="width:{progress}%;"></span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.write("")
        a1, a2, a3 = st.columns([1, 1, 2], gap="small")
        with a1:
            if st.button("Edit record", key="prof_edit", width="stretch"):
                go("update", record.student_id)
        with a2:
            if st.button("Back to directory", key="prof_back", width="stretch"):
                go("students")

# ---------------------------------------------------------------------------
# FOOTER
# ---------------------------------------------------------------------------

md(
    '<div class="footer">University ERP System · Student Management Module · Academic Session 2026–27</div>',
    unsafe_allow_html=True,
)
