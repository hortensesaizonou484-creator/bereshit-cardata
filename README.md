# Car Data Collection : projet final

Structure : `app.py` (Streamlit), `scraper.py` (Selenium), `cleaning.py`, `db.py` (SQLite), `config.py`,
`data/raw/` (CSV Web Scraper bruts), `data/db/cars.db` (créée automatiquement).

## Lancer en local
    pip install -r requirements.txt
    streamlit run app.py

## Déploiement (Streamlit Community Cloud)
Pousser le dépôt sur GitHub, créer l'app en pointant sur `app.py`. `packages.txt` installe Chromium
et son driver pour Selenium (mode headless).
