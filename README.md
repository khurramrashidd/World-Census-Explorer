<p align="center">
  <img src="assets/logo.png" width="96" alt="World Census Explorer logo"/>
</p>

<h1 align="center">🌍 World Census Explorer</h1>
<p align="center"><b>Population data for 217 countries, India's Census 2011 by district, and the US 1994 census sample</b><br/>
by <a href="https://ibtidaatech.com">Ibtidaa Tech</a> — <i>From Beginning to Impact</i></p>

<p align="center">
  <img alt="SDG 17" src="https://img.shields.io/badge/SDG%2017-Partnerships%20(data)-19486A"/>
  <img alt="SDG 5" src="https://img.shields.io/badge/SDG%205-Gender%20Equality-FF3A21"/>
  <img alt="SDG 10" src="https://img.shields.io/badge/SDG%2010-Reduced%20Inequalities-DD1367"/>
  <img alt="SDG 4" src="https://img.shields.io/badge/SDG%204-Quality%20Education-C5192D"/>
  <img alt="SDG 3" src="https://img.shields.io/badge/SDG%203-Good%20Health-4C9F38"/>
</p>

**Live app:** <https://khurramrashid6893-census-web-app-census-data-app-bc84pd.streamlit.app/>

![Country profile](assets/screenshots/country.png)

## ✨ What it does

| Page | What you get |
|---|---|
| **Country Profile** | All 30 indicators for any of 217 countries or 15 regional totals — population, age & sex, health, education, work & income, electricity — each with the **year it refers to**; trends, age structure, life expectancy by sex; PDF/HTML/CSV report. |
| **Compare Countries** | Up to 5 countries/regions over time for any indicator, latest-value table and bar chart, CSV of every indicator. |
| **World Map** | Choropleth by indicator and year with optional gap-filling (hover shows each country's year), top/bottom 10, spread by world region, **boundary disclaimer**. |
| **India Census 2011** | 35 states/UTs and 640 districts: population, households, sex ratio, age, literacy, education, workers, household amenities, SC/ST and religion; state rankings, district rankings within a state, state or district profile vs India, PDF/HTML/CSV. |
| **US Sample 1994** | Interactive explorer of the classic 32,561-person extract: filters, share earning over $50K by education/occupation/…, age and hours charts, clear 1994 disclaimer. |
| **Data & About** | Which year each dataset is from, live-refresh status, sources and licences, the list of indicators with coverage, map disclaimer, privacy. |
| **Everywhere** | English, हिन्दी and اردو (right-to-left, numbers kept readable); live date, time and weather (GPS or city search, Open-Meteo); Ibtidaa Tech design; works on mobile. |

![World map](assets/screenshots/world_map.png)

## 🗓️ Years — read before quoting a number

* **World:** World Bank estimates 1960–2025. The latest year differs by indicator and country (literacy and inequality come from surveys and can be several years old) — the app shows the year next to every value.
* **India:** Census 2011 (reference date 1 March 2011), India's most recent completed census. **Census 2027 is under way** (houselisting April–September 2026, population enumeration February 2027) and its results are not yet published. Boundaries are as in 2011 (e.g. Telangana within Andhra Pradesh, Ladakh within Jammu and Kashmir).
* **United States:** a 1994 extract; incomes are in 1994 dollars.

### Live refresh

On the server, the app asks the World Bank API (no key needed) for the last few years of every indicator
once a day. If that works, newer values replace the bundled ones; if not, it silently uses the bundled
snapshot in `data/world/` and retries at most once an hour. The Data & About page shows which is in use.
To update the bundled snapshot yourself: `python tools/build_world_data.py`.

## ✅ Data checks

India's figures are computed from the district file and checked against the official 2011 totals:
population 1,210,854,977 · sex ratio 943 · workers 39.8% · SC 16.6% · ST 8.6% · households with electric
lighting 67.2%, latrine 46.9%, LPG 28.5%, tap water 43.5%, TV 47.2%, internet 3.1%.
(The file's `Households` column counts census houses; true households — 246.7 million — are the sum of the
household-size columns, which is what the app uses.) Literates are shown as % of total population; the
official 74.04% literacy rate uses people aged 7+, who are not separated in this file.

![India Census 2011](assets/screenshots/india.png)

## 🗂️ Project structure

```
census_data_app.py        entry point (file name kept so the existing Streamlit deployment keeps working)
views/                    one file per page
core/
  world.py  live.py       World Bank snapshot + daily live refresh with fallback
  india.py  us.py         India Census 2011 measures, US 1994 sample
  report.py viz.py        PDF/HTML/CSV reports, charts
  i18n.py   ui.py         English/Hindi/Urdu strings, Streamlit helpers, weather card
  weather.py branding.py
data/world/               indicators.csv.gz (30 indicators × 232 places × 1960–2025), places.csv, meta.json
data/india/               india_districts_census_2011.csv (640 districts)
data/us/                  adult.csv (UCI Adult, 1994)
tools/build_world_data.py rebuild the world snapshot
tests/                    38 tests: data checks, live refresh, reports, every page in every language
```

## 🏃 Run locally (Windows, VS Code terminal)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest -q
streamlit run census_data_app.py
```

All tests pass on Python 3.12 and 3.13 with the newest versions allowed by `requirements.txt`
(Streamlit 1.68, pandas 3.1, Plotly 7.2) and the oldest (Streamlit 1.44, pandas 2.2.2, Plotly 5.22).

## 🧭 Map disclaimer

Map boundaries come from the charting library's base map and are for illustration only. They do not
represent any official position on borders and may differ from India's official map (for example in
Jammu & Kashmir, Ladakh and Arunachal Pradesh).

## 📚 Sources and licences

* World Bank, *World Development Indicators* — CC BY 4.0 (snapshot via
  [datasets/world-development-indicators](https://github.com/datasets/world-development-indicators); live via api.worldbank.org).
* Census of India 2011, district tables — Office of the Registrar General & Census Commissioner, India.
* Becker, B. & Kohavi, R. (1996). *Adult* [dataset]. UCI Machine Learning Repository — CC BY 4.0.
* Country names and UN regions: [datasets/country-codes](https://github.com/datasets/country-codes) (UN M49).

## 👨‍💻 Author

**Khurram Rashid** — Ibtidaa Tech (MSME/Udyam registered) ·
[ibtidaatech@gmail.com](mailto:ibtidaatech@gmail.com) · [ibtidaatech.com](https://ibtidaatech.com)

📘 This project began during my learning journey at **WhiteHat Jr** and has been rebuilt under Ibtidaa Tech.

## Licence

© 2026 Ibtidaa Tech. All rights reserved. The code is here to read. To use, copy or change it, ask ibtidaatech@gmail.com
first. Parts made by others keep their own licences. See [LICENSE](LICENSE).
