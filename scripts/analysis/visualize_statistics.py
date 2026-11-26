import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "cleaned"
DATA_DIR.mkdir(parents=True, exist_ok=True)

articles = pd.read_csv(DATA_DIR / "articles_cleaned.csv")
article_categories = pd.read_csv(DATA_DIR / "article_categories_cleaned.csv")

links_with_lang = article_categories.merge(
    articles[["id", "language_code"]],
    left_on="article_id",
    right_on="id",
    how="left"
)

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

df = article_counts.merge(link_counts, on="language_code", how="left")
df["total_category_links"] = df["total_category_links"].fillna(0)
df["avg_categories_per_article"] = df["total_category_links"] / df["article_count"]

print(df)

plt.figure(figsize=(10, 6))
plt.bar(df["language_code"], df["avg_categories_per_article"])
plt.title("Average Categories per Article")
plt.xlabel("Language")
plt.ylabel("Average Categories")
plt.savefig(DATA_DIR / "category_density_chart.png", bbox_inches="tight")
plt.close()

print("Corrected category density chart generated.")
