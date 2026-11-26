import pandas as pd
import re
from pathlib import Path
from sqlalchemy import create_engine

# =========================
# 1. DATABASE CONNECTION
# =========================

DB_USER = "postgres"
DB_PASSWORD = "musa"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "wiki-science-analysis"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "cleaned"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# =========================
# 2. LOAD DATA
# =========================

articles = pd.read_sql("SELECT * FROM articles", engine)
categories = pd.read_sql("SELECT * FROM categories", engine)
article_categories = pd.read_sql("SELECT * FROM article_categories", engine)

print("Original articles:", len(articles))
print("Original categories:", len(categories))
print("Original article-category links:", len(article_categories))


# =========================
# 3. BASIC NORMALIZATION
# =========================

def normalize_text(text):
    if pd.isna(text):
        return ""
    text = str(text)
    text = text.replace("_", " ")
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


articles["title_clean"] = articles["title"].apply(normalize_text)
categories["category_clean"] = categories["source_category_name"].apply(normalize_text)
categories["canonical_clean"] = categories["canonical_name"].apply(normalize_text)


# =========================
# 4. REMOVE DUPLICATE ARTICLES
# =========================

articles = articles.drop_duplicates(
    subset=["wikipedia_page_id", "language_code"],
    keep="first"
)

articles = articles.drop_duplicates(
    subset=["title_clean", "language_code"],
    keep="first"
)

print("After duplicate removal:", len(articles))


# =========================
# 5. CATEGORY CLEANING
# =========================

maintenance_patterns = [
    # English
    "articles needing",
    "articles with",
    "all articles",
    "all orphaned articles",
    "pages using",
    "pages with",
    "pages containing",
    "cs1",
    "errors",
    "template",
    "templates",
    "tracking",
    "wikidata",
    "cleanup",
    "maintenance",
    "stub",
    "stubs",
    "redirect",
    "redirects",
    "hidden categories",
    "parser",
    "lua",
    "citation",
    "citations",
    "webarchive",
    "short description",
    "coordinates",
    "commons category",
    "portal",
    "articles lacking",
    "articles containing",
    "potentially dated",
    "all pages needing",
    "use dmy dates",
    "use mdy dates",

    # Arabic
    "تصنيف:بوابة",
    "جميع المقالات",
    "جميع مقالات",
    "مقالات البذور",
    "مقالات تحوي",
    "مقالات بحاجة",
    "مقالات تحتاج",
    "صيانة",
    "صفحات تستخدم",
    "وصلات إنترويكي",
    "بذرة",
    "قوالب",
    "قالب",
    "أخطاء",
    "ويكي بيانات",
    "تصنيف مخفي",
    "الاستشهاد",
    "صفحات بها",
    "مقالات متعلقة",
    "أرشيف الإنترنت",
    "واي باك",

    # Persian
    "رده:مقاله‌های دارای",
    "رده:یادکردهای",
    "رده:صفحه‌های",
    "رده:مقاله‌های",
    "رده‌های پنهان",
    "ویکی‌داده",
    "نگهداری",
    "الگو",
    "خطا",

    # Turkish
    "Kategori:Tüm",
    "taslak",
    "Vikipedi maddeleri",
    "şablon",
    "Vikiveri",
    "bakım",
    "hata",
    "Bilgi alt kutulu maddeler",

    # German
    "Wikipedia",
    "Vorlage",
    "Belege fehlen",
]

def is_maintenance_category(text):
    text = normalize_text(text).lower()
    return any(pattern.lower() in text for pattern in maintenance_patterns)


categories["is_maintenance"] = categories["category_clean"].apply(is_maintenance_category)

clean_categories = categories[~categories["is_maintenance"]].copy()

print("After maintenance category removal:", len(clean_categories))


# Remove year/date-heavy categories
year_pattern = re.compile(r"\b(19|20)\d{2}\b")

clean_categories = clean_categories[
    ~clean_categories["category_clean"].apply(
        lambda x: bool(year_pattern.search(str(x)))
    )
].copy()

print("After year/date category removal:", len(clean_categories))


# =========================
# 6. PASHTO-SPECIFIC CATEGORY CLEANING
# =========================

def is_noisy_pashto_category(text):
    text = normalize_text(text)

    noisy_terms = [
        "ويکيپېډيا",
        "ويکيډاټا",
        "کينډۍ",
        "template",
        "tracking",
        "wikidata",
        "maintenance",
        "stub",
        "error",
        "pages using",
        "articles with",
    ]

    if any(term.lower() in text.lower() for term in noisy_terms):
        return True

    has_english = re.search(r"[A-Za-z]", text)
    has_arabic_script = re.search(r"[\u0600-\u06FF]", text)

    # Remove only long English-only metadata categories
    if has_english and not has_arabic_script and len(text.split()) > 5:
        return True

    return False


ps_noisy_categories = categories[
    (categories["language_code"] == "ps") &
    (categories["category_clean"].apply(is_noisy_pashto_category))
]

ps_noisy_ids = set(ps_noisy_categories["id"])

clean_categories = clean_categories[
    ~clean_categories["id"].isin(ps_noisy_ids)
].copy()

print("Pashto noisy categories removed:", len(ps_noisy_ids))
print("After Pashto-specific category cleaning:", len(clean_categories))


# =========================
# 7. ARTICLE CLEANING
# =========================

def contains_pattern(text, patterns):
    text = normalize_text(text).lower()
    return any(pattern.lower() in text for pattern in patterns)


non_topic_patterns = [
    # People / biographies
    "births",
    "deaths",
    "people",
    "person",
    "scientists",
    "engineers",
    "programmers",
    "academics",
    "researchers",
    "computer scientists",

    # Organizations
    "company",
    "companies",
    "corporation",
    "organization",
    "organisation",
    "university",
    "institute",
    "laboratory",
    "foundation",

    # Events / publications
    "conference",
    "symposium",
    "workshop",
    "journal",
    "proceedings",

    # Persian / Arabic / Turkish common terms
    "دانشگاه",
    "شرکت",
    "افراد",
    "زادگان",
    "درگذشتگان",
    "مؤسسة",
    "جامعة",
    "شركة",
    "أشخاص",
    "مواليد",
    "وفيات",
    "Üniversite",
    "şirket",
    "kişiler",
    "doğumlular",
    "ölümlüler",
]

disambiguation_patterns = [
    "(disambiguation)",
    "disambiguation",
    "ابهام‌زدایی",
    "ابهام زدایی",
    "توضيح",
    "توضیح",
    "نام‌های مشابه",
]

list_patterns = [
    "list of",
    "lists of",
    "فهرست",
    "liste",
    "listesi",
]


# Remove articles linked to non-topic categories
valid_category_ids = set(clean_categories["id"])

article_categories_temp = article_categories[
    article_categories["category_id"].isin(valid_category_ids)
].copy()

article_cat_text = article_categories_temp.merge(
    clean_categories[["id", "category_clean"]],
    left_on="category_id",
    right_on="id",
    how="left"
)

bad_article_ids_from_categories = set(
    article_cat_text[
        article_cat_text["category_clean"].apply(
            lambda x: contains_pattern(x, non_topic_patterns)
        )
    ]["article_id"]
)

articles["is_non_topic_title"] = articles["title_clean"].apply(
    lambda x: contains_pattern(x, non_topic_patterns)
)

articles["is_disambiguation"] = articles["title_clean"].apply(
    lambda x: contains_pattern(x, disambiguation_patterns)
)

articles["is_list_article"] = articles["title_clean"].apply(
    lambda x: contains_pattern(x, list_patterns)
)

bad_article_ids_from_titles = set(
    articles[
        articles["is_non_topic_title"]
        | articles["is_disambiguation"]
        | articles["is_list_article"]
    ]["id"]
)

bad_article_ids = bad_article_ids_from_categories.union(bad_article_ids_from_titles)

clean_articles = articles[~articles["id"].isin(bad_article_ids)].copy()

print("After non-topic, disambiguation, and list article removal:", len(clean_articles))


# =========================
# 8. ARTICLE LENGTH FILTER
# =========================

def min_length_by_language(row):
    lang = row["language_code"]
    length = row["article_length"]

    if pd.isna(length):
        return True

    if lang == "en":
        return length >= 300
    elif lang == "de":
        return length >= 250
    elif lang in ["tr", "ar", "fa"]:
        return length >= 150
    elif lang == "ps":
        return length >= 50
    else:
        return length >= 100


clean_articles = clean_articles[
    clean_articles.apply(min_length_by_language, axis=1)
].copy()

print("After article length filtering:", len(clean_articles))


# =========================
# 9. CLEAN ARTICLE-CATEGORY LINKS
# =========================

valid_article_ids = set(clean_articles["id"])
valid_category_ids = set(clean_categories["id"])

article_categories_clean = article_categories[
    article_categories["article_id"].isin(valid_article_ids)
    & article_categories["category_id"].isin(valid_category_ids)
].copy()

article_categories_clean = article_categories_clean.drop_duplicates(
    subset=["article_id", "category_id"],
    keep="first"
)

print("Clean article-category links:", len(article_categories_clean))


# =========================
# 10. SAVE CLEANED FILES
# =========================

clean_articles.to_csv(DATA_DIR / "articles_cleaned.csv", index=False)
clean_categories.to_csv(DATA_DIR / "categories_cleaned.csv", index=False)
article_categories_clean.to_csv(DATA_DIR / "article_categories_cleaned.csv", index=False)

print("Cleaned files saved to:", DATA_DIR)


# =========================
# 11. CLEANING SUMMARY
# =========================

summary = clean_articles.groupby("language_code").agg(
    article_count=("id", "count"),
    avg_article_length=("article_length", "mean"),
    avg_reference_count=("reference_count", "mean"),
    avg_category_count=("category_count", "mean")
).reset_index()

summary.to_csv(DATA_DIR / "cleaning_summary_by_language.csv", index=False)

print("\nCleaning summary:")
print(summary)


# =========================
# 12. FINAL CATEGORY DENSITY SUMMARY
# =========================

merged_links = article_categories_clean.merge(
    clean_articles[["id", "language_code"]],
    left_on="article_id",
    right_on="id",
    how="left"
)

article_counts = (
    clean_articles.groupby("language_code")
    .size()
    .reset_index(name="article_count")
)

link_counts = (
    merged_links.groupby("language_code")
    .size()
    .reset_index(name="total_category_links")
)

category_density = article_counts.merge(
    link_counts,
    on="language_code",
    how="left"
)

category_density["total_category_links"] = (
    category_density["total_category_links"]
    .fillna(0)
    .astype(int)
)

category_density["avg_categories_per_article_cleaned"] = (
    category_density["total_category_links"] / category_density["article_count"]
)

category_density.to_csv(
    DATA_DIR / "category_density_after_cleaning.csv",
    index=False
)

print("\nCategory density after cleaning:")
print(category_density)
