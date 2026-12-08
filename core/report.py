"""Country and India-area reports: PDF (English), HTML (UI language) and CSV."""
from __future__ import annotations

import base64
import html
import io
from datetime import datetime, timezone

import pandas as pd
from fpdf import FPDF

from . import i18n, india, viz, world
from .branding import APP_NAME, APP_VERSION, BRAND, COMPANY, COMPANY_EMAIL, COMPANY_SITE, COMPANY_TAGLINE
from .i18n import RTL_LANGUAGES, translate

_REPLACE = {"—": "-", "–": "-", "’": "'", "‘": "'", "“": '"', "”": '"', "…": "...", "≈": "~",
            "→": "->", "•": "-", "×": "x", "₂": "2", "≤": "<=", "≥": ">="}

WORLD_NOTE = ("Source: World Bank, World Development Indicators (CC BY 4.0). Each value shows the year it "
              "refers to; the latest year differs between indicators and countries.")
INDIA_NOTE = ("Source: Census of India 2011 (district tables). 2011 boundaries: e.g. Telangana was part of "
              "Andhra Pradesh and Ladakh part of Jammu and Kashmir. Literates are shown as % of the total "
              "population; the official literacy rate (74.04%) uses people aged 7 and over. India's next "
              "census (Census 2027) is under way; its results are not yet published.")


def _l1(text) -> str:
    s = str(text)
    for a, b in _REPLACE.items():
        s = s.replace(a, b)
    return s.encode("latin-1", "replace").decode("latin-1")


def _hex(c: str):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


class _PDF(FPDF):
    title_text = "Report"

    def header(self):
        self.set_fill_color(*_hex(BRAND["primary"]))
        self.rect(0, 0, self.w, 18, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 13)
        self.set_xy(10, 4)
        self.cell(0, 6, _l1(f"{APP_NAME}  |  {self.title_text}"))
        self.set_font("Helvetica", "", 8)
        self.set_xy(10, 10)
        self.cell(0, 5, _l1(f"{COMPANY} - {COMPANY_TAGLINE}"))
        self.set_text_color(20, 35, 31)
        self.set_y(24)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 7.5)
        self.set_text_color(91, 107, 122)
        self.cell(0, 5, _l1(f"{APP_NAME} v{APP_VERSION} by {COMPANY} | {COMPANY_SITE} | {COMPANY_EMAIL}"
                            f" | Page {self.page_no()}"), align="C")


def _new_pdf(title: str) -> _PDF:
    pdf = _PDF(format="A4")
    pdf.title_text = title
    pdf.set_auto_page_break(True, margin=16)
    pdf.add_page()
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, _l1(f"Generated {_now()}"), new_x="LMARGIN", new_y="NEXT")
    return pdf


def _section(pdf: _PDF, title: str):
    pdf.ln(2)
    pdf.set_text_color(*_hex(BRAND["primary"]))
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, _l1(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(20, 35, 31)
    pdf.set_font("Helvetica", "", 9.5)


def _kv(pdf: _PDF, rows):
    pdf.set_font("Helvetica", "", 9)
    with pdf.table(col_widths=(55, 125), text_align="LEFT", line_height=5.5,
                   first_row_as_headings=False) as table:
        for k, v in rows:
            r = table.row()
            r.cell(_l1(k))
            r.cell(_l1(v))


def _df_table(pdf: _PDF, df: pd.DataFrame, font: float = 8, widths=None):
    pdf.set_font("Helvetica", "", font)
    with pdf.table(text_align="LEFT", line_height=4.8, col_widths=widths) as table:
        head = table.row()
        for c in df.columns:
            head.cell(_l1(c))
        for _, rec in df.iterrows():
            row = table.row()
            for v in rec.values:
                row.cell(_l1(v))


def _image(pdf: _PDF, png: bytes, w: float):
    from PIL import Image
    iw, ih = Image.open(io.BytesIO(png)).size
    h = w * ih / iw
    if pdf.get_y() + h > pdf.h - 16:
        pdf.add_page()
    pdf.image(io.BytesIO(png), x=(pdf.w - w) / 2, w=w)
    pdf.ln(2)


def _note(pdf: _PDF, text: str):
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 4.5, _l1(text), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)


# ---------------------------------------------------------------- country
def country_rows(w: world.World, iso3: str, label) -> list[tuple[str, str, str]]:
    rows = []
    for code in world.INDICATORS:
        v, y = w.latest(iso3, code)
        rows.append((label(code), world.fmt(v, code), str(y) if y else "-"))
    return rows


def country_csv(w: world.World, iso3s: list[str]) -> bytes:
    d = w.wide[w.wide["iso3"].isin(iso3s)].copy()
    d.insert(1, "name", d["iso3"].map(dict(zip(w.places["iso3"], w.places["name"]))))
    return d.dropna(how="all", subset=list(world.INDICATORS)).to_csv(index=False).encode("utf-8-sig")


def country_pdf(w: world.World, iso3: str, en_label) -> bytes:
    name = w.name(iso3)
    pdf = _new_pdf(f"Country profile: {name}")
    _section(pdf, "1. Latest values (year shown for each)")
    _df_table(pdf, pd.DataFrame(country_rows(w, iso3, en_label), columns=["Indicator", "Value", "Year"]),
              font=8, widths=(110, 40, 20))
    _note(pdf, WORLD_NOTE)
    pdf.add_page()
    _section(pdf, "2. Trends")
    for code in ("sp.pop.totl", "sp.dyn.le00.in", "sp.urb.totl.in.zs", "sp.dyn.tfrt.in"):
        s = w.series([iso3], code)
        if len(s):
            _image(pdf, viz.trend_png(s, code, en_label(code)), w=150)
    return bytes(pdf.output())


def country_html(w: world.World, iso3: str, label, lang: str, t) -> bytes:
    rows = country_rows(w, iso3, label)
    table = "<table><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in (t("indicator"), t("value"), t("year"))) + "</tr>"
    table += "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{c}</td></tr>" for a, b, c in rows)
    table += "</table>"
    en = lambda c: i18n.translate(world.key(c), "en")  # chart images: Latin fonts only  # noqa: E731
    imgs = "".join(_img(viz.trend_png(w.series([iso3], c), c, en(c)))
                   for c in ("sp.pop.totl", "sp.dyn.le00.in", "sp.urb.totl.in.zs") if len(w.series([iso3], c)))
    body = f"<h2>{html.escape(t('latest_values'))}</h2>{table}<p class='note'>{html.escape(t('world_note'))}</p>" \
           f"<h2>{html.escape(t('trends'))}</h2>{imgs}"
    return _html(f"{APP_NAME} — {w.name(iso3)}", body, lang)


# ---------------------------------------------------------------- India area
def india_rows(area: pd.Series, nat: pd.Series, label) -> list[tuple[str, str, str]]:
    return [(label(m), india.fmt(area[m], m), india.fmt(nat[m], m)) for m in india.METRICS]


def india_pdf(title: str, area: pd.Series, nat: pd.Series, en_label) -> bytes:
    pdf = _new_pdf(f"India Census 2011: {title}")
    _section(pdf, "1. Profile compared with India")
    _df_table(pdf, pd.DataFrame(india_rows(area, nat, en_label), columns=["Measure", title[:40], "India"]),
              font=8, widths=(95, 45, 40))
    _note(pdf, INDIA_NOTE)
    pdf.add_page()
    _section(pdf, "2. Household amenities (% of households)")
    keys = [m for m, v in india.METRICS.items() if v[3] == "households"]
    _image(pdf, viz.bars_png([en_label(m) for m in keys], [area[m] for m in keys], "Households with ...",
                             ref=[nat[m] for m in keys]), w=160)
    return bytes(pdf.output())


def india_html(title: str, area: pd.Series, nat: pd.Series, label, lang: str, t) -> bytes:
    rows = india_rows(area, nat, label)
    table = "<table><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in (t("measure"), title, t("india"))) + "</tr>"
    table += "".join(f"<tr><td>{html.escape(a)}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</table>"
    body = f"<h2>{html.escape(title)}</h2>{table}<p class='note'>{html.escape(t('india_note'))}</p>"
    return _html(f"{APP_NAME} — {title} (Census 2011)", body, lang)


def table_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


# ---------------------------------------------------------------- HTML
def _img(png: bytes) -> str:
    return f'<img style="max-width:100%;height:auto" src="data:image/png;base64,{base64.b64encode(png).decode()}"/>'


def _html(title: str, body: str, lang: str) -> bytes:
    rtl = lang in RTL_LANGUAGES
    b = BRAND
    doc = f"""<!DOCTYPE html><html lang="{lang}" dir="{'rtl' if rtl else 'ltr'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<style>
body{{font-family:'Segoe UI','Noto Sans','Noto Sans Devanagari','Noto Nastaliq Urdu',sans-serif;margin:0;background:{b['bg']};color:{b['ink']}}}
header{{background:{b['primary']};color:#fff;padding:18px 28px}} header h1{{margin:0;font-size:22px}} header p{{margin:4px 0 0;opacity:.85}}
main{{max-width:980px;margin:0 auto;padding:20px 24px}} h2{{color:{b['primary']};border-bottom:2px solid {b['accent']};padding-bottom:4px}}
table{{border-collapse:collapse;width:100%;background:#fff;margin:8px 0 16px}} th,td{{border:1px solid {b['border']};padding:6px 10px;text-align:start;font-size:14px}}
th{{background:#eef3fa}} .note{{color:{b['muted']};font-size:13px}} 
footer{{text-align:center;color:{b['muted']};font-size:13px;padding:20px}}
</style></head><body>
<header><h1>{html.escape(title)}</h1><p>{APP_NAME} · {COMPANY} — {COMPANY_TAGLINE} · {_now()}</p></header>
<main>{body}</main>
<footer>{APP_NAME} v{APP_VERSION} · <a href="{COMPANY_SITE}">{COMPANY}</a> · {COMPANY_EMAIL}</footer>
</body></html>"""
    return doc.encode("utf-8")


def _rows_html(rows) -> str:
    return "<table>" + "".join(f"<tr><th>{html.escape(str(k))}</th><td>{html.escape(str(v))}</td></tr>"
                               for k, v in rows) + "</table>"


