import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "cleaned"
DATA_DIR.mkdir(parents=True, exist_ok=True)

articles = pd.read_csv(DATA_DIR / "articles_cleaned.csv")
categories = pd.read_csv(DATA_DIR / "categories_cleaned.csv")
article_categories = pd.read_csv(DATA_DIR / "article_categories_cleaned.csv")

# =========================
# ARTICLE COUNTS
# =========================

article_counts = (
    articles.groupby("language_code")
    .size()
    .reset_index(name="article_count")
)

# =========================
# CATEGORY COUNTS
# =========================

category_counts = (
    categories.groupby("language_code")
    .size()
    .reset_index(name="category_count")
)

# =========================
# AVG ARTICLE LENGTH
# =========================

avg_length = (
    articles.groupby("language_code")["article_length"]
    .mean()
    .reset_index(name="avg_article_length")
)

# =========================
# CATEGORY LINKS PER LANGUAGE
# =========================

links_with_lang = article_categories.merge(
    articles[["id", "language_code"]],
    left_on="article_id",
    right_on="id",
    how="left"
)

category_links = (
    links_with_lang.groupby("language_code")
    .size()
    .reset_index(name="total_category_links")
)

# =========================
# MERGE SAFELY
# =========================

final_stats = article_counts.merge(
    category_counts,
    on="language_code",
    how="left"
)

final_stats = final_stats.merge(
    avg_length,
    on="language_code",
    how="left"
)

final_stats = final_stats.merge(
    category_links,
    on="language_code",
    how="left"
)

final_stats["category_count"] = final_stats["category_count"].fillna(0).astype(int)
final_stats["total_category_links"] = final_stats["total_category_links"].fillna(0).astype(int)

final_stats["avg_categories_per_article"] = (
    final_stats["total_category_links"] / final_stats["article_count"]
)

final_stats = final_stats[
    [
        "language_code",
        "article_count",
        "category_count",
        "avg_article_length",
        "avg_categories_per_article",
        "total_category_links",
    ]
]

final_stats.to_csv(
    DATA_DIR / "final_language_statistics.csv",
    index=False
)

print(final_stats)
