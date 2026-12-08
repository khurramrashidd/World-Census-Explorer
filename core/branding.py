"""Ibtidaa Tech brand constants, SDG colours and page CSS."""
from __future__ import annotations

APP_VERSION = "2.0.0"
APP_NAME = "World Census Explorer"
COMPANY = "Ibtidaa Tech"
COMPANY_TAGLINE = "From Beginning to Impact"
COMPANY_EMAIL = "ibtidaatech@gmail.com"
COMPANY_SITE = "https://ibtidaatech.com"
DEVELOPER = "Khurram Rashid"
APP_URL = "https://khurramrashid6893-census-web-app-census-data-app-bc84pd.streamlit.app/"
SOURCE_URL = "https://github.com/khurramrashidd/Census_web_app"

BRAND = {
    "primary": "#0F4784",   # Ibtidaa navy (from the company logo)
    "primary_dark": "#0A3361",
    "accent": "#F2A93B",    # Ibtidaa amber
    "green": "#2E8B57",     # positive / low-risk accent
    "bg": "#F6F8FC",        # ibtidaatech.com theme colour
    "card": "#FFFFFF",
    "ink": "#14231F",
    "muted": "#5B6B7A",
    "border": "#E3E8F0",
}

# Official UN SDG colours - used only as accents.
SDG = {
    3: {"color": "#4C9F38", "key": "sdg3"},
    4: {"color": "#C5192D", "key": "sdg4"},
    5: {"color": "#FF3A21", "key": "sdg5"},
    10: {"color": "#DD1367", "key": "sdg10"},
    17: {"color": "#19486A", "key": "sdg17"},
}
CORE_SDGS = (17, 5, 10)
SUPPORTING_SDGS = (4, 3)
SDG_URL = "https://sdgs.un.org/goals/goal{n}"


def css(rtl: bool = False) -> str:
    b = BRAND
    rtl_css = """
    [data-testid="stMain"] .stMarkdown, [data-testid="stMain"] h1, [data-testid="stMain"] h2,
    [data-testid="stMain"] h3, [data-testid="stMain"] p, [data-testid="stMain"] li,
    [data-testid="stMain"] [data-testid="stCaptionContainer"], [data-testid="stSidebar"] .stMarkdown,
    [data-testid="stWidgetLabel"], .as-card, .as-hero, .as-footer, .as-stat {
        direction: rtl; text-align: right;
        font-family: 'Noto Nastaliq Urdu', 'Noto Naskh Arabic', 'Jameel Noori Nastaleeq', serif;
        line-height: 2.0;
    }
    """ if rtl else ""
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;600&family=Noto+Sans+Devanagari:wght@400;600&display=swap');
:root {{ --as-primary:{b['primary']}; --as-accent:{b['accent']}; --as-ink:{b['ink']}; }}
.block-container {{ padding-top: 3.2rem; padding-bottom: 1rem; max-width: 1250px; }}
html, body, [class*="css"] {{ font-family: 'Inter', 'Segoe UI', 'Noto Sans Devanagari', sans-serif; }}
.as-header {{
    display:flex; align-items:center; gap:14px; padding:14px 20px; margin-bottom:14px;
    background: linear-gradient(110deg, {b['primary']} 0%, {b['primary_dark']} 70%, #123f2c 100%);
    border-radius:16px; color:#fff; box-shadow:0 6px 20px rgba(15,71,132,.18);
}}
.as-header .t1 {{ font-size:1.45rem; font-weight:700; letter-spacing:.2px; line-height:1.2; }}
.as-header .t2 {{ font-size:.88rem; opacity:.9; }}
.as-header .pill {{
    margin-left:auto; background:{b['accent']}; color:#1b1300; font-weight:600; font-size:.78rem;
    padding:5px 12px; border-radius:999px; white-space:nowrap;
}}
.as-spectrum {{ height:4px; border-radius:4px; margin:-8px 0 16px 0;
    background:linear-gradient(90deg,#6a00ff,#0066ff,#00b3b3,#2ecc40,#ffdc00,#ff851b,#ff4136,#85144b); }}
.as-card {{
    background:{b['card']}; border:1px solid {b['border']}; border-radius:14px; padding:16px 18px;
    box-shadow:0 1px 3px rgba(16,24,40,.05); height:100%;
}}
.as-card h4 {{ margin:0 0 6px 0; color:{b['primary']}; font-size:1.02rem; }}
.as-card p {{ margin:0; color:{b['muted']}; font-size:.92rem; }}
.as-hero {{
    background: radial-gradient(1200px 300px at 0% 0%, #e8f1fb 0%, {b['bg']} 60%);
    border:1px solid {b['border']}; border-radius:18px; padding:26px 28px; margin-bottom:10px;
}}
.as-hero h1 {{ color:{b['primary']}; font-size:1.9rem; line-height:1.25; margin:0 0 10px 0; }}
.as-hero p {{ color:{b['ink']}; font-size:1.02rem; margin:0; }}
.as-sdg {{
    display:inline-flex; align-items:center; gap:8px; padding:6px 12px 6px 6px; margin:3px 6px 3px 0;
    border-radius:999px; background:#fff; border:1px solid {b['border']}; font-size:.86rem;
    color:{b['ink']}; text-decoration:none;
}}
.as-sdg, .as-sdg:hover, .as-sdg * {{ text-decoration:none !important; }}
.as-sdg b {{ color:#fff; border-radius:999px; padding:2px 9px; font-size:.8rem; }}
.as-sdg-card {{ border-left:6px solid var(--c); }}
.as-stats {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(175px, 1fr)); gap:10px; margin:4px 0 14px 0; }}
.as-stat {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:10px 14px; }}
.as-stat .l {{ font-size:.82rem; color:{b['muted']}; line-height:1.3; min-height:1.3em; }}
.as-stat .v {{ font-size:1.45rem; font-weight:600; color:{b['primary']}; direction:ltr; unicode-bidi:isolate;
              display:inline-block; margin-top:2px; }}
.as-stat .s {{ font-size:.75rem; color:{b['muted']}; margin-top:2px; }}
.as-stat .s b {{ background:#EEF3FA; border-radius:6px; padding:1px 6px; font-weight:500; direction:ltr; unicode-bidi:isolate; }}
.as-footer {{
    margin-top:28px; padding:14px 4px 4px 4px; border-top:1px solid {b['border']};
    color:{b['muted']}; font-size:.84rem; text-align:center;
}}
.as-footer a {{ color:{b['primary']}; text-decoration:none; }}
div[data-testid="stMetric"] {{
    background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:10px 14px;
}}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {{
    color:{b['primary']}; font-size:1.45rem !important; overflow:visible !important; text-overflow:clip !important; }}
div[data-testid="stMetricLabel"] p {{ font-size:.82rem; }}
{rtl_css}
</style>
"""


LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <rect x="2" y="2" width="60" height="60" rx="14" fill="#0F4784"/>
  <circle cx="30" cy="30" r="17" fill="#2C78C4"/>
  <path d="M13 30 H47 M30 13 V47" stroke="#BFE0FF" stroke-width="1.6"/>
  <ellipse cx="30" cy="30" rx="8" ry="17" fill="none" stroke="#BFE0FF" stroke-width="1.6"/>
  <path d="M15.5 22 H44.5 M15.5 38 H44.5" stroke="#BFE0FF" stroke-width="1.3"/>
  <circle cx="44" cy="44" r="9" fill="#F2A93B"/>
  <circle cx="44" cy="41.2" r="2.6" fill="#0F4784"/>
  <path d="M38.8 49.5 C39.6 45.6 48.4 45.6 49.2 49.5 Z" fill="#0F4784"/>
</svg>"""
