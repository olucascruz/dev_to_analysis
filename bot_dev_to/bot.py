from botcity.web import WebBot
from scraping_data import devto_scraping_data
import json
import csv
import sys
from config.bot_config import webbot_config, RESULTS_DIR

# Maximum number of articles to collect. None = all the page loads.
MAX_ARTICLES = 150

def main():
    webbot = webbot_config(WebBot())
    try:
        # Opens the dev.to website.
        webbot.browse("https://dev.to/top/week")
        webbot.maximize_window()

        list_dict_stories = devto_scraping_data(webbot, max_articles=MAX_ARTICLES)

        if not list_dict_stories:
            print("[erro] nenhum artigo coletado: a estrutura da página pode ter mudado. Nada foi gravado.")
            sys.exit(1)

        for story_dict in list_dict_stories:
            story_dict["tags"] = ', '.join(story_dict["tags"])

        RESULTS_DIR.mkdir(parents=True, exist_ok=True)

        json_file_path = RESULTS_DIR / "data.json"
        csv_file_path = RESULTS_DIR / "data.csv"

        with open(json_file_path, "w", encoding="utf-8") as arquivo_json:
            json.dump(list_dict_stories, arquivo_json)

        header = list_dict_stories[0].keys()
        rows_written = 0

        with open(csv_file_path, "w", newline="", encoding="utf-8") as arquivo_csv:
            writer_csv = csv.DictWriter(arquivo_csv, fieldnames=header)

            # Escrever o cabeçalho
            writer_csv.writeheader()

            # Escrever os dados
            for dictionary in list_dict_stories:
                try:
                    writer_csv.writerow(dictionary)
                    rows_written += 1
                except Exception as err:
                    print(f"[aviso] artigo {dictionary.get('id')} não gravado no CSV: {type(err).__name__}: {err}")

        print(list_dict_stories)
        print(f"{len(list_dict_stories)} artigos coletados, {rows_written} gravados no CSV em {RESULTS_DIR}")

        # Wait 3 seconds before closing
        webbot.wait(3000)
    finally:
        # Always close the browser, even if something above failed.
        webbot.stop_browser()


if __name__ == '__main__':
    main()
