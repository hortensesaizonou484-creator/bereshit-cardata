import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

import db
from cleaning import clean_source_1, clean_source_2
from config import *

st.set_page_config(page_title="BERESHIT CarData", page_icon="🚗", layout="wide")

# Chart palette: orange / rust brown / cream tones
WARM = ["#F97316", "#7C2D12", "#FB923C", "#C2410C", "#FDBA74", "#9A3412", "#EA580C", "#FED7AA"]
px.defaults.color_discrete_sequence = WARM
px.defaults.color_continuous_scale = ["#FFEDD5", "#F97316", "#7C2D12"]
px.defaults.template = "simple_white"

SOURCES = {
    "Source 1: Dakar-Auto": dict(table=TABLE_1, raw=RAW_SOURCE_1, max_pages=2780, default=3),
    "Source 2: Gaaraas": dict(table=TABLE_2, raw=RAW_SOURCE_2, max_pages=100, default=3),
}

# ------------------------------------------------------------------ Style
st.markdown("""
<style>
@keyframes fadeUp { from {opacity:0; transform:translateY(14px);} to {opacity:1; transform:none;} }
.hero {
    background: radial-gradient(circle at 85% 15%, rgba(249,115,22,.55), transparent 45%),
                linear-gradient(135deg, #7C2D12 0%, #9A3412 55%, #F97316 140%);
    color: #FFF7ED; border-radius: 22px; padding: 2.6rem 2rem; margin-bottom: 1.4rem;
    text-align: center; box-shadow: 0 10px 28px rgba(124,45,18,.25);
    animation: fadeUp .6s ease both;
}
.hero h1 { color:#FFF7ED !important; font-size: 2.6rem; letter-spacing:.04em; margin:0; padding:0; }
.hero h1 span { color:#F97316; }
.hero p { color:#FFEDD5 !important; margin:.6rem auto 0; max-width: 760px; font-size:1.05rem; }
.hero.small { padding: 1.4rem 1.6rem; text-align:left; }
.hero.small h1 { font-size: 1.8rem; }
.chips { margin-top:1rem; }
.chip { display:inline-block; background:rgba(255,247,237,.15); border:1px solid rgba(255,247,237,.35);
        color:#FFF7ED; border-radius:999px; padding:.25rem .8rem; margin:.15rem; font-size:.85rem; }
[data-testid="stMetric"] {
    background:#FFEDD5; border-left:6px solid #F97316; border-radius:14px; padding:1rem 1.2rem;
    transition: transform .2s ease, box-shadow .2s ease; animation: fadeUp .5s ease both;
}
[data-testid="stMetric"]:hover { transform: translateY(-4px); box-shadow:0 8px 20px rgba(124,45,18,.18); }
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
    border-radius: 12px; border: 2px solid #7C2D12; transition: all .2s ease; font-weight:600;
}
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {
    transform: translateY(-3px) scale(1.02); box-shadow:0 8px 18px rgba(249,115,22,.35);
    border-color:#F97316;
}
.stButton > button[kind="primary"], .stLinkButton > a[kind="primary"] { background:#F97316; color:#FFF7ED; border-color:#F97316; }
.stTabs [data-baseweb="tab"] { font-weight:600; }
.stTabs [aria-selected="true"] { color:#F97316; }
div[data-testid="stExpander"] { border-radius:12px; border:1px solid #FDBA74; }
</style>
""", unsafe_allow_html=True)


def hero(title, subtitle="", small=True, chips=()):
    chips_html = "".join(f'<span class="chip">{c}</span>' for c in chips)
    st.markdown(
        f'<div class="hero {"small" if small else ""}"><h1>{title}</h1>'
        f'{f"<p>{subtitle}</p>" if subtitle else ""}'
        f'{f"<div class=chips>{chips_html}</div>" if chips_html else ""}</div>',
        unsafe_allow_html=True)


# ------------------------------------------------------------------ Navigation
PAGES = ["🏠 Home", "🕷️ Scraper (Selenium)", "⬇️ Raw data (Web Scraper)",
         "📊 Dashboard", "📝 Evaluation forms"]
if "page" not in st.session_state:
    st.session_state["page"] = PAGES[0]


def go(p):
    st.session_state["page"] = p


st.sidebar.title("🚗 BERESHIT CarData")
page = st.sidebar.radio("Navigation", PAGES, key="page")


# ---------------------------------------------------------------- Accueil
if page == "🏠 Home":
    hero("BERESHIT <span>CarData</span>",
         "Final Data Collection project: this app scrapes car listings from Dakar-Auto and "
         "Gaaraas over multiple pages, cleans them, stores them in a SQL database and "
         "turns them into an interactive dashboard.",
         small=False,
         chips=["Python", "Selenium", "Web Scraper", "SQLite", "Streamlit", "Plotly"])
    c1, c2 = st.columns(2)
    for col, (name, s) in zip((c1, c2), SOURCES.items()):
        n = len(db.load(s["table"]))
        col.metric(f"{name}: rows in database", f"{n:,}".replace(",", " "))
    st.write("")
    st.subheader("Where do you want to go?")
    b1, b2, b3, b4 = st.columns(4)
    b1.button("🕷️ Scrape data", on_click=go, args=(PAGES[1],), use_container_width=True)
    b2.button("⬇️ Raw data", on_click=go, args=(PAGES[2],), use_container_width=True)
    b3.button("📊 Dashboard", on_click=go, args=(PAGES[3],), use_container_width=True)
    b4.button("📝 Evaluate the app", on_click=go, args=(PAGES[4],), use_container_width=True)


# ---------------------------------------------------------------- Scraping
elif page == "🕷️ Scraper (Selenium)":
    hero("Scrape multiple pages",
         "Scraping with Selenium only. Cleaning is applied on demand to the selected pages, "
         "then the clean data is saved in the SQLite database.")
    name = st.selectbox("Source", list(SOURCES))
    s = SOURCES[name]
    c1, c2 = st.columns(2)
    start = c1.number_input("Start page", 1, s["max_pages"], 1)
    end = c2.number_input("End page", 1, s["max_pages"], min(s["default"], s["max_pages"]))
    if end - start + 1 > 30:
        st.warning("More than 30 pages: scraping will be slow. Prefer smaller batches.")
    replace = st.checkbox("Replace the existing data of this source", value=False)

    if st.button("🚀 Start scraping", type="primary"):
        if end < start:
            st.error("The end page must be greater than or equal to the start page.")
        else:
            from scraper import get_driver, scrape_source_1, scrape_source_2
            bar = st.progress(0.0, text="Starting the browser…")
            driver = None
            try:
                driver = get_driver()
                scrape = scrape_source_1 if name.startswith("Source 1") else scrape_source_2
                raw = scrape(driver, int(start), int(end), progress=lambda p, t: bar.progress(p, text=t))
            except Exception as e:
                st.error(f"Scraping error: {e}")
                raw = pd.DataFrame()
            finally:
                if driver:
                    driver.quit()
            if raw.empty:
                st.warning("No data retrieved.")
            else:
                clean = clean_source_1(raw) if name.startswith("Source 1") else clean_source_2(raw)
                total = db.save(clean, s["table"], replace=replace)
                bar.progress(1.0, text="Done")
                st.success(f"{len(raw)} listings scraped → {len(clean)} after cleaning. "
                           f"The table now contains {total} rows.")
                st.dataframe(clean, use_container_width=True)
                st.download_button("Download this cleaned batch (CSV)",
                                   clean.to_csv(index=False).encode("utf-8"),
                                   f"{s['table']}_batch.csv", "text/csv")


# ---------------------------------------------------------------- Brut
elif page == "⬇️ Raw data (Web Scraper)":
    hero("Raw data (uncleaned)",
         "Files obtained with the Web Scraper Chrome extension, without any cleaning.")
    for name, s in SOURCES.items():
        st.subheader(name)
        if s["raw"].exists():
            df = pd.read_csv(s["raw"], encoding="utf-8-sig")
            st.write(f"{len(df):,} rows × {df.shape[1]} columns".replace(",", " "))
            st.dataframe(df.head(100), use_container_width=True)
            st.download_button(f"⬇️ Download {s['raw'].name}", s["raw"].read_bytes(),
                               s["raw"].name, "text/csv", key=name)
        else:
            st.warning(f"File not found: {s['raw'].name}")


# ---------------------------------------------------------------- Dashboard
elif page == "📊 Dashboard":
    hero("Dashboard of cleaned data", "Interactive charts built from the data scraped with Selenium. Use the filters on the left.")
    name = st.radio("Source", list(SOURCES), horizontal=True)
    df = db.load(SOURCES[name]["table"])
    if df.empty:
        st.info("No data in the database for this source. Go to \"Scraper (Selenium)\" to collect some.")
        st.stop()

    # filters
    with st.sidebar.expander("Filters", expanded=True):
        brands = st.multiselect("Brand", sorted(df["brand"].dropna().unique()))
        if brands:
            df = df[df["brand"].isin(brands)]
        ymin, ymax = int(df["year"].min()), int(df["year"].max())
        if ymin < ymax:
            yr = st.slider("Year", ymin, ymax, (ymin, ymax))
            df = df[df["year"].between(*yr)]
    if df.empty:
        st.warning("No rows match these filters.")
        st.stop()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Listings", f"{len(df):,}".replace(",", " "))
    k2.metric("Median price (FCFA)", f"{int(df['price'].median()):,}".replace(",", " "))
    k3.metric("Median mileage", f"{int(df['mileage'].median()):,} km".replace(",", " "))
    k4.metric("Median year", int(df["year"].median()))

    cap = df["price"].quantile(0.99)  # avoid extreme prices crushing the charts
    plot_df = df[df["price"] <= cap]
    a, b = st.columns(2)
    top = df["brand"].value_counts().head(10).reset_index()
    top.columns = ["brand", "count"]
    a.plotly_chart(px.bar(top, x="count", y="brand", orientation="h", title="Top 10 brands")
                   .update_yaxes(autorange="reversed"), use_container_width=True)
    b.plotly_chart(px.histogram(plot_df, x="price", nbins=40, title="Price distribution (FCFA)"),
                   use_container_width=True)

    c, d = st.columns(2)
    avg = plot_df.groupby("year", as_index=False)["price"].mean()
    c.plotly_chart(px.line(avg, x="year", y="price", markers=True, title="Average price by year"),
                   use_container_width=True)
    d.plotly_chart(px.scatter(plot_df, x="mileage", y="price", opacity=0.5,
                              title="Price vs mileage"), use_container_width=True)

    gear = "transmission" if "transmission" in df else "gearbox_type"
    e, f = st.columns(2)
    e.plotly_chart(px.pie(df, names=gear, title="Transmission"), use_container_width=True)
    if name.startswith("Source 1"):
        f.plotly_chart(px.pie(df, names="fuel_type", title="Fuel type"), use_container_width=True)
        g, h = st.columns(2)
        g.plotly_chart(px.pie(df, names="condition", title="Condition"), use_container_width=True)
        cat = df["vehi_categ"].value_counts().reset_index()
        cat.columns = ["category", "count"]
        h.plotly_chart(px.bar(cat, x="category", y="count", title="Vehicle categories"),
                       use_container_width=True)
    else:
        reg = df["region"].value_counts().reset_index()
        reg.columns = ["region", "count"]
        f.plotly_chart(px.bar(reg, x="region", y="count", title="Region of sale"),
                       use_container_width=True)

    with st.expander("View data"):
        st.dataframe(df, use_container_width=True)


# ---------------------------------------------------------------- Forms
else:
    hero("Application evaluation forms", "Your feedback helps us improve the application. Choose a form below.")
    t1, t2 = st.tabs(["Kobo", "Google Forms"])
    with t1:
        st.write("Click the button to fill in the Kobo evaluation form (opens in a new tab).")
        st.link_button("📋 Open the Kobo form", KOBO_URL, type="primary")
    with t2:
        st.link_button("Open the Google Forms form", GOOGLE_FORM_URL)
        components.iframe(GOOGLE_FORM_URL + "?embedded=true", height=900, scrolling=True)
