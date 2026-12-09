"""Scraping with Selenium only (no BeautifulSoup), same logic as the class notebooks."""
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import URL_SOURCE_1, URL_SOURCE_2

ATTR_LIST = "[class='listing-card__attribute-list list-inline mb-0']"


def get_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,1600")
    # Streamlit Cloud (packages.txt installs chromium + chromium-driver)
    import os
    if os.path.exists("/usr/bin/chromium"):
        options.binary_location = "/usr/bin/chromium"
        service = webdriver.ChromeService(executable_path="/usr/bin/chromedriver")
        return webdriver.Chrome(service=service, options=options)
    return webdriver.Chrome(options=options)  # local: Selenium Manager


def _safe(fn):
    try:
        return fn()
    except Exception:
        return None


def _at(lst, i):
    """Safe list access: returns None instead of raising IndexError."""
    try:
        return lst[i]
    except (IndexError, TypeError):
        return None


def _load(driver, url, css):
    driver.get(url)
    try:
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, css)))
    except Exception:
        pass
    time.sleep(0.5)
    return driver.find_elements(By.CSS_SELECTOR, css)


def scrape_source_1(driver, start_page, end_page, progress=None):
    rows = []
    n = end_page - start_page + 1
    for i, page in enumerate(range(start_page, end_page + 1)):
        containers = _load(driver, URL_SOURCE_1.format(page), "[class='listing-card']")
        for c in containers:
            title = _safe(lambda: c.find_element(By.CSS_SELECTOR, "a").get_attribute("title").split())
            condition = _safe(lambda: c.find_element(By.CLASS_NAME, "badge.badge-pill.badge-primary.ml-2").text)
            attrs = _safe(lambda: c.find_element(By.CSS_SELECTOR, ATTR_LIST).text.split())
            rows.append({
                "brand": _at(title, 0),
                "model": " ".join(title[1:-1]) if title and len(title) > 2 else None,
                "year": _at(title, -1) if title and len(title) > 1 else None,
                "condition": condition,
                "price": _safe(lambda: c.find_element(By.CSS_SELECTOR, "h3").text),
                "mileage": _at(attrs, 2),
                "transmission": _at(attrs, 4),
                "fuel_type": _at(attrs, -1) if attrs and len(attrs) > 4 else None,
                "owner": _safe(lambda: c.find_element(By.CSS_SELECTOR, "[class='time-author m-0']").text),
                "img_url": _safe(lambda: c.find_element(By.TAG_NAME, "img").get_attribute("src")),
                "vehi_categ": _safe(lambda: c.find_element(
                    By.CLASS_NAME, "listing-card__header__category.font-weight-lighter.mb-1").text),
                "condition_raw": condition,
            })
        if progress:
            progress((i + 1) / n, f"Dakar-Auto : page {page} ({len(rows)} annonces)")
    return pd.DataFrame(rows)


def scrape_source_2(driver, start_page, end_page, progress=None):
    rows = []
    n = end_page - start_page + 1
    for i, page in enumerate(range(start_page, end_page + 1)):
        containers = _load(driver, URL_SOURCE_2.format(page), "a.common-ad-card")
        for c in containers:
            title = _safe(lambda: c.find_element(By.CSS_SELECTOR, "h4").get_attribute("title").split())
            values = _safe(lambda: c.find_elements(By.CSS_SELECTOR, "div.value"))
            rows.append({
                "brand": " ".join(title[1:-1]) if title and len(title) > 2 else None,
                "model": _at(title, -1) if title and len(title) > 1 else None,
                "year": _at(title, 0),
                "price": _safe(lambda: c.find_element(By.CSS_SELECTOR, "span.price").text),
                "mileage": _safe(lambda: values[1].text) if values else None,
                "gearbox_type": _safe(lambda: c.find_element(By.CSS_SELECTOR, "div.transmission").text),
                "region": _safe(lambda: c.find_element(By.CSS_SELECTOR, "div.location").text),
            })
        if progress:
            progress((i + 1) / n, f"Gaaraas : page {page} ({len(rows)} annonces)")
    return pd.DataFrame(rows)
