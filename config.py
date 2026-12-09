from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "db" / "cars.db"
RAW_SOURCE_1 = BASE_DIR / "data" / "raw" / "dakar_auto_raw.csv"
RAW_SOURCE_2 = BASE_DIR / "data" / "raw" / "gaaraas_raw.csv"

URL_SOURCE_1 = "https://dakar-auto.com/senegal/voitures-4?&page={}"
URL_SOURCE_2 = "https://www.gaaraas.com/fr/users/dakar-auto?page={}"

TABLE_1 = "source_1_table"
TABLE_2 = "source_2_table"

KOBO_URL = "https://ee.kobotoolbox.org/x/JqzUNYOX"
GOOGLE_FORM_URL = ("https://docs.google.com/forms/d/e/"
                   "1FAIpQLSfDJ_xh7Pp2R8wzeHaOCoIxSksuSOCUQ7PR3xHbHegOsWYM0g/viewform")
