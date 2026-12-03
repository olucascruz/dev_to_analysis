from botcity.web import WebBot, Browser, By


def only_digits(text: str) -> str:
    """Keeps only the digits of a text ("185 reactions" -> "185")."""
    return "".join(char for char in text if char.isdigit())


def get_number_reactions(story) -> str:
    """Returns the number of reactions of a card, or "0" if it has no counter."""
    counters = story.find_elements_by_class_name("aggregate_reactions_counter")
    if not counters:
        return "0"
    return only_digits(counters[0].get_attribute("innerHTML")) or "0"


def get_number_comments(story) -> str:
    """Returns the number of comments of a card, or "0" if it has none.

    The comments link is the one whose href ends with "#comments".
    """
    links = story.find_element_by_class_name("crayons-story__details").find_elements_by_tag_name("a")
    comment_links = [link for link in links if (link.get_attribute("href") or "").endswith("#comments")]
    if not comment_links:
        return "0"
    return only_digits(comment_links[0].text) or "0"


def scrape_story(story) -> dict:
    """Extracts the data of a single article card."""
    title = story.find_element_by_tag_name("a").get_attribute("innerHTML")
    title = title.replace("amp;", "")

    div_with_tags = story.find_element_by_class_name("crayons-story__tags")
    tags = div_with_tags.find_elements_by_tag_name("a")

    list_tags = []
    for tag in tags:
        text = tag.text[2:]
        list_tags.append(text)

    time_to_read = story.find_element_by_tag_name("small").text[:-9]

    return {
        "id": story.get_attribute("data-feed-content-id"),
        "title": title,
        "number_reactions": get_number_reactions(story),
        "number_comments": get_number_comments(story),
        "tags": list_tags,
        "minutes_to_read": time_to_read,
    }


def devto_scraping_data(bot: WebBot) -> list:
    list_dict_stories = []
    stories = bot.find_elements("crayons-story", By.CLASS_NAME)
    for story in stories:
        # Cards without data-content-user-id are not articles (e.g. billboards).
        if not story.get_attribute("data-content-user-id"):
            continue

        feed_id = story.get_attribute("data-feed-content-id")
        try:
            list_dict_stories.append(scrape_story(story))
        except Exception as err:
            # One broken card must not discard the others.
            print(f"[aviso] card {feed_id} ignorado: {type(err).__name__}: {err}")

    return list_dict_stories
