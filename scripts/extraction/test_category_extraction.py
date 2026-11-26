import os
import sys
import json

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from config import CATEGORY_SEEDS
from extraction.wikipedia_client import WikipediaClient


if len(sys.argv) < 2:
    print("Usage: python scripts/extraction/test_category_extraction.py <language_code>")
    print("Example: python scripts/extraction/test_category_extraction.py en")
    sys.exit(1)


LANGUAGE_CODE = sys.argv[1]

if LANGUAGE_CODE not in CATEGORY_SEEDS:
    print(f"No category seeds found for language: {LANGUAGE_CODE}")
    sys.exit(1)


BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    LANGUAGE_CODE
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

OUTPUT_PATH = os.path.join(
    OUTPUT_DIR,
    "computer_science_articles.json"
)

client = WikipediaClient(LANGUAGE_CODE)

all_articles = []

for category in CATEGORY_SEEDS[LANGUAGE_CODE]:

    print(f"\nExtracting category: {category}")

    articles = client.get_recursive_category_articles(
        category_name=category,
        max_depth=1,
        max_categories=20
    )

    all_articles.extend(articles)


unique_articles = {}

for article in all_articles:
    pageid = article.get("pageid")

    if pageid:
        unique_articles[pageid] = {
            "pageid": pageid,
            "title": article.get("title")
        }


final_articles = list(unique_articles.values())

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(
        final_articles,
        file,
        ensure_ascii=False,
        indent=2
    )


print("\nExtraction completed.")
print(f"Language: {LANGUAGE_CODE}")
print(f"Unique articles: {len(final_articles)}")
print(f"Saved to: {OUTPUT_PATH}")