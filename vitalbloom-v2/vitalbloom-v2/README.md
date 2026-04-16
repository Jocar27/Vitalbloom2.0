# Vitalbloom — Self-Updating Health Website (No-Build Edition)

Zero dependencies. Zero build step. Zero cost. Drop the files into a GitHub
repo, connect to Vercel, and it works instantly.

---

## How it works

Articles are stored as plain `.json` files in the `articles/` folder.
The homepage and article pages are plain `.html` files that fetch and
render the JSON at runtime. No compiler, no framework, no `npm install`.

Vercel just serves static files — which is what it's best at.

---

## Setup (15 minutes)

### 1 — Create a GitHub repo and upload these files

Go to github.com → New repository → call it `vitalbloom` → upload all files.

### 2 — Connect to Vercel

1. Go to vercel.com → Add New Project → import your GitHub repo
2. On the config screen:
   - **Framework Preset → Other**
   - Leave everything else blank (no build command needed)
3. Click Deploy

Your site is live. That's it.

### 3 — Get a free Gemini API key

1. Go to https://aistudio.google.com/app/apikey
2. Sign in with Google → Create API key (free, no card needed)

### 4 — Add the key to GitHub

GitHub repo → Settings → Secrets and variables → Actions
→ New secret → Name: `GEMINI_API_KEY` → paste your key

---

## Adding new article topics

Open `topics.csv` and add rows at the bottom:

```
My new topic,Longevity,Any notes for the AI,,,
```

The automation always picks the first row where `published` is not `yes`.

---

## Triggering manually

GitHub repo → Actions → "Generate weekly article" → Run workflow

---

## File structure

```
vitalbloom/
├── index.html              # Homepage
├── article.html            # Article reader (shared by all articles)
├── shared.css              # Shared styles
├── vercel.json             # Routing config (no build needed)
├── articles/
│   ├── index.html          # Article listing page
│   ├── index.json          # Master article list (auto-updated)
│   ├── mitochondria-metabolic-engine.json
│   ├── cold-exposure-dopamine.json
│   └── gut-brain-axis.json
├── generate_article.py     # Automation script
├── topics.csv              # Editorial calendar
└── .github/workflows/
    └── generate-article.yml
```
