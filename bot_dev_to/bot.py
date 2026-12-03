from datetime import datetime
import sys

from botcity.web import WebBot

from config.bot_config import webbot_config, DATA_DIR
from scraping_data import devto_scraping_data
from storage import save_extraction

SOURCE_URL = "https://dev.to/top/week"

# Maximum number of articles to collect. None = all the page loads.
MAX_ARTICLES = 150

def main():
    webbot = webbot_config(WebBot())
    try:
        extracted_at = datetime.now().astimezone()
        webbot.browse(SOURCE_URL)
        webbot.maximize_window()

        list_dict_stories = devto_scraping_data(webbot, max_articles=MAX_ARTICLES)

        if not list_dict_stories:
            print("[erro] nenhum artigo coletado: a estrutura da página pode ter mudado. Nada foi gravado.")
            sys.exit(1)

        save_extraction(DATA_DIR, list_dict_stories, SOURCE_URL, extracted_at)

        # Wait 3 seconds before closing
        webbot.wait(3000)
    finally:
        # Always close the browser, even if something above failed.
        webbot.stop_browser()


if __name__ == '__main__':
    main()
