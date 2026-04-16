#!/usr/bin/env python3
"""
Vitalbloom Article Generator — JSON Edition
---------------------------------------------
Writes articles as .json files (no build step needed).
Updates articles/index.json with the new article metadata.
Uses Google Gemini API (completely free).

Get your free key at: https://aistudio.google.com/app/apikey
"""

import os, re, csv, json, datetime, urllib.request

API_KEY     = os.environ["GEMINI_API_KEY"]
MODEL       = "gemini-1.5-flash"
ARTICLES_DIR = "articles"
TOPICS_FILE  = "topics.csv"
INDEX_FILE   = "articles/index.json"

VALID_CATEGORIES = [
    "Longevity","Metabolic health","Neuroscience","Sleep science",
    "Gut microbiome","Movement","Nutrition","Recovery"
]

PROMPT = """You are the editorial voice of Vitalbloom — a health and biohacking publication.

Writing style:
- Scientific but accessible: use precise terminology immediately followed by a plain-English explanation
- Warm and curious, never preachy or alarmist
- Evidence-first: reference real mechanisms and research findings
- Practical: every article ends with concrete, actionable steps
- Honest about uncertainty

Article structure:
- 3–5 subheadings using ## (H2)
- One blockquote per article (key insight, formatted with >)
- A practical action section near the end
- Total length: 600–800 words

Respond ONLY with a JSON object. No markdown fences. No preamble. Pure JSON.

Required fields:
{
  "slug": "kebab-case-url-slug",
  "title": "Article title",
  "description": "One sentence, 20-30 words",
  "category": "One of: Longevity, Metabolic health, Neuroscience, Sleep science, Gut microbiome, Movement, Nutrition, Recovery",
  "readTime": "X min read",
  "tags": ["tag1", "tag2", "tag3"],
  "body": "Full markdown body starting with ## first subheading"
}"""


def load_next_topic():
    if not os.path.exists(TOPICS_FILE):
        raise FileNotFoundError(f"{TOPICS_FILE} not found")
    with open(TOPICS_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)
    for row in rows:
        if row.get("published","").strip().lower() != "yes":
            return {"row": row, "rows": rows, "fieldnames": fieldnames}
    print("No unpublished topics remaining.")
    return None


def mark_published(data):
    for row in data["rows"]:
        if row["topic"] == data["row"]["topic"]:
            row["published"] = "yes"
            row["published_date"] = datetime.date.today().isoformat()
    with open(TOPICS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data["fieldnames"])
        writer.writeheader()
        writer.writerows(data["rows"])


def call_gemini(topic, category, notes):
    msg = f"{PROMPT}\n\nWrite a Vitalbloom article about: {topic}"
    if category: msg += f"\nCategory: {category}"
    if notes:    msg += f"\nNotes: {notes}"

    payload = json.dumps({
        "contents": [{"parts": [{"text": msg}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2000}
    }).encode()

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"
    req = urllib.request.Request(url, data=payload, headers={"Content-Type":"application/json"}, method="POST")

    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())

    text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    text = re.sub(r"^```json\s*","",text)
    text = re.sub(r"^```\s*","",text)
    text = re.sub(r"```$","",text).strip()
    return json.loads(text)


def slugify(text):
    text = text.lower()
    text = re.sub(r"[^\w\s-]","",text)
    text = re.sub(r"[\s_]+","-",text)
    return re.sub(r"-+","-",text).strip("-")


def write_article_json(article):
    os.makedirs(ARTICLES_DIR, exist_ok=True)
    slug     = article.get("slug") or slugify(article["title"])
    category = article.get("category","Longevity")
    if category not in VALID_CATEGORIES:
        category = "Longevity"
    today = datetime.date.today().strftime("%B %-d, %Y")

    doc = {
        "slug":        slug,
        "title":       article["title"],
        "description": article["description"],
        "category":    category,
        "readTime":    article.get("readTime","6 min read"),
        "date":        today,
        "featured":    False,
        "tags":        article.get("tags",[]),
        "body":        article.get("body","")
    }

    filepath = os.path.join(ARTICLES_DIR, f"{slug}.json")
    with open(filepath,"w",encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print(f"✓ Written {filepath}")
    return doc


def update_index(doc):
    index = []
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE,encoding="utf-8") as f:
            index = json.load(f)

    # Remove if already exists (re-run safety)
    index = [a for a in index if a["slug"] != doc["slug"]]

    # Prepend new article
    index.insert(0, {
        "slug":        doc["slug"],
        "title":       doc["title"],
        "description": doc["description"],
        "category":    doc["category"],
        "readTime":    doc["readTime"],
        "date":        doc["date"],
        "featured":    False
    })

    with open(INDEX_FILE,"w",encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    print(f"✓ Updated {INDEX_FILE}")


def main():
    print("── Vitalbloom Article Generator ──")
    data = load_next_topic()
    if not data:
        return

    row      = data["row"]
    topic    = row["topic"]
    category = row.get("category","")
    notes    = row.get("notes","")
    print(f"→ Topic: {topic}")

    article = call_gemini(topic, category, notes)
    print(f"→ Title: {article.get('title')}")

    doc = write_article_json(article)
    update_index(doc)
    mark_published(data)
    print("── Done ──")


if __name__ == "__main__":
    main()
