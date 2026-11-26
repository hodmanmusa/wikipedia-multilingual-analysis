import pandas as pd
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "cleaned"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# =========================
# LOAD CLEANED DATA
# =========================

articles = pd.read_csv(DATA_DIR / "articles_cleaned.csv")
categories = pd.read_csv(DATA_DIR / "categories_cleaned.csv")
article_categories = pd.read_csv(DATA_DIR / "article_categories_cleaned.csv")

print("=" * 60)
print("DATASET VALIDATION")
print("=" * 60)


# =========================
# BASIC COUNTS
# =========================

print("\nBASIC COUNTS")
print("-" * 60)

print("Articles:", len(articles))
print("Categories:", len(categories))
print("Article-category links:", len(article_categories))


# =========================
# PER-LANGUAGE ARTICLE COUNTS
# =========================

print("\nPER-LANGUAGE ARTICLE COUNTS")
print("-" * 60)

print(
    articles["language_code"]
    .value_counts()
    .sort_index()
)


# =========================
# PER-LANGUAGE CATEGORY COUNTS
# =========================

print("\nPER-LANGUAGE CATEGORY COUNTS")
print("-" * 60)

print(
    categories["language_code"]
    .value_counts()
    .sort_index()
)


# =========================
# ARTICLE-CATEGORY LINKS PER LANGUAGE
# =========================

links_with_lang = article_categories.merge(
    articles[["id", "language_code"]],
    left_on="article_id",
    right_on="id",
    how="left"
)

print("\nARTICLE-CATEGORY LINKS PER LANGUAGE")
print("-" * 60)

print(
    links_with_lang["language_code"]
    .value_counts()
    .sort_index()
)


# =========================
# AVG CATEGORIES PER ARTICLE
# =========================

article_counts = (
    articles.groupby("language_code")
    .size()
    .reset_index(name="article_count")
)

link_counts = (
    links_with_lang.groupby("language_code")
    .size()
    .reset_index(name="total_category_links")
)

density = article_counts.merge(
    link_counts,
    on="language_code",
    how="left"
)

density["total_category_links"] = density["total_category_links"].fillna(0).astype(int)

density["avg_categories_per_article"] = (
    density["total_category_links"] / density["article_count"]
)

print("\nCATEGORY DENSITY")
print("-" * 60)

print(density)


# =========================
# TOP 30 CATEGORIES OVERALL
# =========================

merged = article_categories.merge(
    categories,
    left_on="category_id",
    right_on="id",
    how="left"
)

print("\nTOP 30 CATEGORIES OVERALL")
print("-" * 60)

print(
    merged["category_clean"]
    .value_counts()
    .head(30)
)


# =========================
# TOP 10 CATEGORIES PER LANGUAGE
# =========================

merged_with_lang = merged.merge(
    articles[["id", "language_code"]],
    left_on="article_id",
    right_on="id",
    how="left",
    suffixes=("_category", "_article")
)

print("\nTOP 10 CATEGORIES PER LANGUAGE")
print("-" * 60)

for lang in sorted(articles["language_code"].dropna().unique()):
    print(f"\nLanguage: {lang}")

    lang_top = (
        merged_with_lang[merged_with_lang["language_code_article"] == lang]["category_clean"]
        .value_counts()
        .head(10)
    )

    if lang_top.empty:
        print("No category links found.")
    else:
        print(lang_top)


# =========================
# CHECK MAINTENANCE LEFTOVERS
# =========================

maintenance_keywords = [
    # English
    "template",
    "tracking",
    "wikidata",
    "stub",
    "cleanup",
    "articles needing",
    "articles with",
    "articles lacking",
    "pages using",
    "pages with",
    "errors",
    "maintenance",
    "all orphaned articles",
    "citation",
    "webarchive",

    # Arabic
    "جميع مقالات",
    "مقالات البذور",
    "قالب",
    "قوالب",
    "صيانة",
    "صفحات تستخدم",
    "ويكي بيانات",
    "أخطاء",
    "الاستشهاد",

    # Persian
    "رده:مقاله‌های دارای",
    "رده:یادکردهای",
    "ویکی‌داده",
    "نگهداری",
    "الگو",
    "خطا",

    # Turkish
    "taslak",
    "şablon",
    "vikiveri",
    "bakım",
    "hata",

    # Pashto
    "ويکيپېډيا",
    "ويکيډاټا",
    "کينډۍ",
]

def contains_maintenance(text):
    text = str(text).lower()
    return any(k.lower() in text for k in maintenance_keywords)

remaining = categories[
    categories["category_clean"].apply(contains_maintenance)
]

print("\nREMAINING POSSIBLE MAINTENANCE CATEGORIES")
print("-" * 60)

print("Count:", len(remaining))

if len(remaining) > 0:
    print(
        remaining[["language_code", "category_clean"]]
        .drop_duplicates()
        .head(30)
    )


# =========================
# PASHTO CATEGORY CHECK
# =========================

print("\nPASHTO CATEGORY CHECK")
print("-" * 60)

ps_categories = categories[categories["language_code"] == "ps"]

print("Pashto categories:", len(ps_categories))

if len(ps_categories) > 0:
    print("\nSample Pashto categories:")
    print(
        ps_categories["category_clean"]
        .dropna()
        .drop_duplicates()
        .head(30)
    )

ps_links = links_with_lang[links_with_lang["language_code"] == "ps"]

print("\nPashto article-category links:", len(ps_links))

if len(ps_links) == 0:
    print("WARNING: Pashto articles have no category links after cleaning.")


# =========================
# ENGLISH-LETTER CATEGORY CHECK FOR PASHTO
# =========================

def has_english_letters(text):
    return bool(re.search(r"[A-Za-z]", str(text)))

ps_english_categories = ps_categories[
    ps_categories["category_clean"].apply(has_english_letters)
]

print("\nPashto categories containing English letters:", len(ps_english_categories))

if len(ps_english_categories) > 0:
    print(
        ps_english_categories[["category_clean"]]
        .drop_duplicates()
        .head(20)
    )


# =========================
# ARTICLE LENGTH STATISTICS
# =========================

print("\nARTICLE LENGTH STATS")
print("-" * 60)

print(
    articles.groupby("language_code")["article_length"]
    .describe()
)


# =========================
# ORPHAN RELATIONSHIP CHECK
# =========================

print("\nORPHAN RELATIONSHIP CHECK")
print("-" * 60)

valid_article_ids = set(articles["id"])
valid_category_ids = set(categories["id"])

orphan_article_links = article_categories[
    ~article_categories["article_id"].isin(valid_article_ids)
]

orphan_category_links = article_categories[
    ~article_categories["category_id"].isin(valid_category_ids)
]

print("Links with missing article_id:", len(orphan_article_links))
print("Links with missing category_id:", len(orphan_category_links))


print("\nValidation complete.")
