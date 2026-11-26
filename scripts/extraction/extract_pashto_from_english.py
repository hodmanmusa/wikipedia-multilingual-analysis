import os
import json
import time
import requests


# -----------------------------------
# PATH SETUP
# -----------------------------------

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

EN_RAW_PATH = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "en",
    "computer_science_articles.json"
)

PS_RAW_DIR = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "ps"
)

os.makedirs(PS_RAW_DIR, exist_ok=True)

PS_OUTPUT_PATH = os.path.join(
    PS_RAW_DIR,
    "computer_science_articles.json"
)


# -----------------------------------
# API CONFIG
# -----------------------------------

EN_API = "https://en.wikipedia.org/w/api.php"
PS_API = "https://ps.wikipedia.org/w/api.php"

HEADERS = {
    "User-Agent": "WikipediaResearchBot/1.0 (Academic Research Project; contact: musahodman1@gmail.com)"
}

REQUEST_SLEEP_SECONDS = 4
BATCH_SLEEP_SECONDS = 15
BATCH_SIZE = 50


# -----------------------------------
# FILTERING
# -----------------------------------

def is_relevant_title(title):
    excluded_keywords = [
        "computer scientist",
        "engineer",
        "professor",
        "researcher",
        "mathematician",
        "programmer",
        "entrepreneur",
        "company",
        "university",
        "conference",
        "journal",
        "award",
        "list of",
        "timeline of",
        "history of"
    ]

    title_lower = title.lower()

    for keyword in excluded_keywords:
        if keyword in title_lower:
            return False

    return True


# -----------------------------------
# REQUEST HANDLING
# -----------------------------------

def make_request(url, params, retries=5):
    for attempt in range(retries):

        try:
            response = requests.get(
                url,
                params=params,
                headers=HEADERS,
                timeout=30
            )

            if response.status_code == 429:
                wait_time = 20 + attempt * 10
                print(f"Rate limited. Sleeping {wait_time} seconds...")
                time.sleep(wait_time)
                continue

            response.raise_for_status()

            time.sleep(REQUEST_SLEEP_SECONDS)

            return response.json()

        except Exception as e:
            wait_time = 10 + attempt * 5
            print(f"Request failed: {e}")
            print(f"Sleeping {wait_time} seconds before retry...")
            time.sleep(wait_time)

    return None


# -----------------------------------
# GET PASHTO LINKS FROM ENGLISH
# -----------------------------------

def get_pashto_links_batch(page_ids):
    page_ids_string = "|".join(
        str(page_id)
        for page_id in page_ids
    )

    params = {
        "action": "query",
        "prop": "langlinks",
        "pageids": page_ids_string,
        "lllang": "ps",
        "lllimit": "max",
        "format": "json"
    }

    data = make_request(
        EN_API,
        params
    )

    if not data:
        return []

    pages = data.get("query", {}).get("pages", {})

    pashto_titles = []

    for page_id, page_data in pages.items():

        langlinks = page_data.get("langlinks", [])

        for link in langlinks:

            title = link.get("*")

            if title:
                pashto_titles.append(title)

    return pashto_titles


# -----------------------------------
# GET PASHTO PAGE IDS
# -----------------------------------

def get_pashto_page_ids_batch(titles):
    if not titles:
        return []

    titles_string = "|".join(titles)

    params = {
        "action": "query",
        "titles": titles_string,
        "format": "json"
    }

    data = make_request(
        PS_API,
        params
    )

    if not data:
        return []

    pages = data.get("query", {}).get("pages", {})

    articles = []

    for page_id, page_data in pages.items():

        if page_id == "-1":
            continue

        articles.append(
            {
                "pageid": int(page_id),
                "title": page_data.get("title")
            }
        )

    return articles


# -----------------------------------
# MAIN SCRIPT
# -----------------------------------

with open(EN_RAW_PATH, "r", encoding="utf-8") as file:
    english_articles = json.load(file)


filtered_english_articles = [
    article
    for article in english_articles
    if article.get("pageid")
    and is_relevant_title(article.get("title", ""))
]

print(f"English articles before filtering: {len(english_articles)}")
print(f"English articles after filtering: {len(filtered_english_articles)}")

pashto_articles = {}

for i in range(0, len(filtered_english_articles), BATCH_SIZE):

    batch = filtered_english_articles[i:i + BATCH_SIZE]

    page_ids = [
        article["pageid"]
        for article in batch
    ]

    print(f"\nChecking batch {i // BATCH_SIZE + 1}")

    pashto_titles = get_pashto_links_batch(page_ids)

    print(f"Pashto titles found in batch: {len(pashto_titles)}")

    pashto_batch_articles = get_pashto_page_ids_batch(
        pashto_titles
    )

    for article in pashto_batch_articles:

        pashto_articles[article["pageid"]] = article

        print(f"Found Pashto article: {article['title']}")

    print(f"Sleeping {BATCH_SLEEP_SECONDS} seconds before next batch...")
    time.sleep(BATCH_SLEEP_SECONDS)


# -----------------------------------
# SAVE OUTPUT
# -----------------------------------

final_articles = list(
    pashto_articles.values()
)

with open(PS_OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(
        final_articles,
        file,
        ensure_ascii=False,
        indent=2
    )


print("\nPashto interlanguage extraction completed.")
print(f"Pashto articles found: {len(final_articles)}")
print(f"Saved to: {PS_OUTPUT_PATH}")