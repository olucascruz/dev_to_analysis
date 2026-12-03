from botcity.web import WebBot, By


def only_digits(text: str) -> str:
    """Keeps only the digits of a text ("185 reactions" -> "185")."""
    return "".join(char for char in text if char.isdigit())


def get_number_reactions(story) -> str:
    """Returns the number of reactions of a card, or "0" if it has no counter."""
    counters = story.find_elements(By.CLASS_NAME, "aggregate_reactions_counter")
    if not counters:
        return "0"
    return only_digits(counters[0].get_attribute("innerHTML")) or "0"


def get_number_comments(story) -> str:
    """Returns the number of comments of a card, or "0" if it has none.

    The comments link is the one whose href ends with "#comments".
    """
    links = story.find_element(By.CLASS_NAME, "crayons-story__details").find_elements(By.TAG_NAME, "a")
    comment_links = [link for link in links if (link.get_attribute("href") or "").endswith("#comments")]
    if not comment_links:
        return "0"
    return only_digits(comment_links[0].text) or "0"


def scrape_story(story) -> dict:
    """Extracts the data of a single article card."""
    title = story.find_element(By.TAG_NAME, "a").get_attribute("innerHTML")
    # Cards loaded by scrolling have line breaks and indentation around the title.
    title = title.replace("amp;", "").strip()

    div_with_tags = story.find_element(By.CLASS_NAME, "crayons-story__tags")
    tags = div_with_tags.find_elements(By.TAG_NAME, "a")

    list_tags = []
    for tag in tags:
        text = tag.text[2:]
        list_tags.append(text)

    time_to_read = story.find_element(By.TAG_NAME, "small").text[:-9]

    return {
        "id": story.get_attribute("data-feed-content-id"),
        "title": title,
        "number_reactions": get_number_reactions(story),
        "number_comments": get_number_comments(story),
        "tags": list_tags,
        "minutes_to_read": time_to_read,
    }


def find_article_cards(bot: WebBot) -> list:
    """Returns the article cards loaded on the page.

    Cards without data-content-user-id are not articles (e.g. billboards).
    """
    cards = bot.find_elements("crayons-story", By.CLASS_NAME, waiting_time=5000, ensure_visible=False)
    return [card for card in cards if card.get_attribute("data-content-user-id")]


def load_articles(bot: WebBot, max_articles=None, wait_ms=2500, stable_scrolls=2) -> None:
    """Scrolls the page until no new articles load, or until max_articles are loaded.

    The dev.to feed loads more articles as the page scrolls, until it stops.
    In the tests of 02/12/2026 it stopped at 150 in most runs and at 300 in one.

    Args:
        max_articles: stop as soon as this many articles are loaded (None = no limit).
        wait_ms: wait after each scroll for the new articles to load.
        stable_scrolls: consecutive scrolls without new articles that mean the end of the feed.
    """
    count = len(find_article_cards(bot))
    unchanged = 0
    while unchanged < stable_scrolls:
        if max_articles is not None and count >= max_articles:
            break
        bot.execute_javascript("window.scrollTo(0, document.body.scrollHeight);")
        bot.wait(wait_ms)
        new_count = len(find_article_cards(bot))
        unchanged = unchanged + 1 if new_count == count else 0
        count = new_count
    print(f"{count} artigos carregados na página")


def devto_scraping_data(bot: WebBot, max_articles=None) -> list:
    """Loads the articles of the current page (scrolling) and extracts their data.

    Args:
        max_articles: maximum number of articles to collect (None = all the page loads).
    """
    load_articles(bot, max_articles=max_articles)

    stories = find_article_cards(bot)
    if max_articles is not None:
        stories = stories[:max_articles]

    list_dict_stories = []
    for story in stories:
        feed_id = story.get_attribute("data-feed-content-id")
        try:
            list_dict_stories.append(scrape_story(story))
        except Exception as err:
            # One broken card must not discard the others.
            print(f"[aviso] card {feed_id} ignorado: {type(err).__name__}: {err}")

    return list_dict_stories
