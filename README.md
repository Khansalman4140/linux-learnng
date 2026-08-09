# nixref — Linux Command Reference, Cross-Distro Map & Interview Prep

Now built with **Python** (Jinja2) instead of hand-editing one giant HTML file.
The site itself is still a single static `index.html` — no server, no
JavaScript framework — but you now author content in clean, separate JSON
files under `data/`, and a small Python script (`build.py`) generates the
final page from them.

```
nixref/
├── build.py                 ← run this after editing anything in data/
├── requirements.txt         ← just Jinja2
├── netlify.toml             ← optional: makes Netlify run build.py itself
├── data/
│   ├── commands.json        ← the Commands tab (91 entries, 19 categories)
│   ├── scenarios.json       ← curated Scenarios & Interview Prep tab (18 Q&A)
│   └── practice.json        ← the 250 Practice Bank tab
├── templates/
│   └── site.html.j2         ← the HTML/CSS/JS shell (Jinja2 template)
└── index.html                ← generated output — what actually gets deployed
```

The site has **four tabs**:

1. **Commands** — 91 commands across 19 categories (navigation, permissions,
   users, processes, services, networking, LVM, scripting, **text editors**,
   **filesystem hierarchy**, etc.), each with a summary, a "use when" note,
   real example lines, and — where relevant — known alternative tools.
2. **Cross-Distro Map** — every command that *actually differs* by distro
   family (package managers, firewall front-ends, the sudo/admin group name,
   log paths), generated automatically from `commands.json`.
3. **Scenarios & Interview Prep** — 18 curated scenario-based Q&A, filterable
   by level (Basic / Intermediate / Advanced / Real-World Scenario).
4. **250 Practice Bank** — the full 250-question scenario/interview practice
   set, auto-categorized into 14 topic areas, with its own search + category
   filter pills.

---

## 1. One-time setup

### 1.1 Install Python dependencies
```bash
cd nixref
pip install -r requirements.txt
```

### 1.2 Build once to confirm everything works
```bash
python build.py
```
You should see:
```
Built index.html
  91 commands  (7 distro-specific)
  18 curated scenarios
  250 practice-bank questions
  -> index.html (153,323 bytes)
```
Open the generated `index.html` directly in a browser to preview — still no
server needed for *viewing* the site, only for *building* it.

### 1.3 Push it to GitHub
```bash
git init
git add -A
git commit -m "init: nixref (Python build)"
git remote add origin https://github.com/<your-username>/nixref.git
git branch -M main
git push -u origin main
```

### 1.4 Connect it to Netlify — pick ONE of two setups

**Setup A — Netlify builds it for you (recommended).**
The included `netlify.toml` already tells Netlify to run
`pip install -r requirements.txt && python build.py` on every push and
publish the result. Just:
1. Go to https://app.netlify.com → **Add new site → Import an existing
   project → GitHub** → pick your repo.
2. Netlify reads `netlify.toml` automatically — no manual build settings
   needed. Deploy.

With this setup, **you never need Python installed locally** — just edit
`data/*.json`, commit, push, and Netlify does the build.

**Setup B — you build locally, Netlify just serves the file.**
If you'd rather not give Netlify a build step:
1. Delete or ignore `netlify.toml`.
2. Set **Build command** empty, **Publish directory** `/` in Netlify's UI.
3. Every time you edit `data/*.json`, run `python build.py` locally
   *before* committing, and commit the regenerated `index.html` along with
   your data changes.

Either way: every push to `main` ends with a live, updated site within a
minute or two.

---

## 2. Day-to-day: adding content

Edit the relevant file in `data/`, run `python build.py`, preview
`index.html` in a browser, then ship it:

```bash
python build.py            # only needed if using Setup B above
git add -A
git commit -m "add: <what you added>"
git push
```

`build.py` **validates** every entry before writing `index.html` — missing
fields, duplicate IDs, an invalid `level` or `distro` value, or malformed
JSON will make it exit with a clear error instead of silently shipping a
broken page.

### 2.1 Adding a command — `data/commands.json`

Copy an existing entry as a template:

```json
{
  "id": "unique-short-id",
  "category": "Networking",
  "title": "Short, human title",
  "summary": "One sentence: what the command does.",
  "when": "One or two sentences: the real-world reason you'd reach for this.",
  "examples": [
    "the actual command --with-flags",
    "another example line, same command"
  ],
  "alternatives": "optional: mention a competing tool, or leave as \"\"",
  "universal": true,
  "variants": []
}
```

- `id` — unique, lowercase-with-dashes.
- `category` — reuse an existing category name to group under it, or
  introduce a new string to create a new category automatically — nothing
  else needs updating. This is how **Text Editors** and **Filesystem
  Hierarchy** were added.
- `universal: true` → fill `examples`, leave `variants` empty. Right choice
  for the ~90% of commands that behave identically on every distro.
- `universal: false` → leave `examples` as a placeholder and fill
  `variants` instead:
  ```json
  "universal": false,
  "variants": [
    { "distro": "debian", "label": "Debian / Ubuntu", "cmd": "sudo apt install nginx" },
    { "distro": "redhat", "label": "RHEL / Fedora / CentOS", "cmd": "sudo dnf install nginx" },
    { "distro": "arch",   "label": "Arch / Manjaro", "cmd": "sudo pacman -S nginx" },
    { "distro": "suse",   "label": "openSUSE", "cmd": "sudo zypper install nginx" }
  ]
  ```
  This automatically shows up as a row in the Cross-Distro Map tab too.
  `variants[].distro` must be one of `debian`, `redhat`, `arch`, `suse`.
- `alternatives` — optional one-liner naming a competing tool. `""` if none.

### 2.2 Adding a curated scenario — `data/scenarios.json`

```json
{
  "id": "unique-short-id",
  "level": "Basic",
  "question": "The question, phrased naturally.",
  "answer": "A clear, complete answer in plain prose.",
  "code": ["optional command line 1", "optional command line 2"]
}
```
`level` must be exactly one of `Basic`, `Intermediate`, `Advanced`, or
`Real-World Scenario`. `code` is optional (`[]` is fine).

### 2.3 Adding a question to the 250 Practice Bank — `data/practice.json`

```json
{
  "id": "p251",
  "category": "Networking",
  "question": "How do you do X?",
  "answer": "Plain-prose explanation of the approach.",
  "code": ["the actual command"]
}
```
`category` is free text — the tab builds its filter pills and assigns each
category a color automatically from whatever strings appear in the data.

---

## 3. Quick reference

```bash
# after editing anything in data/*.json
python build.py            # regenerates index.html locally (skip if using Setup A)
git add -A
git commit -m "describe what you added"
git push
# → Netlify deploys, live within a minute or two
```

---

## 4. Adding a 5th distro family (optional, later)

1. In `templates/site.html.j2`, add a pill button next to the existing ones
   in `<div class="pill-row" id="distroPills">`:
   ```html
   <button class="pill" data-distro="alpine">● Alpine</button>
   ```
2. Add matching CSS near the other `.pill[data-distro="..."]` and `.dot.*`
   rules in the same file.
3. Add `{ "distro": "alpine", "label": "Alpine", "cmd": "..." }` to any
   command's `variants` in `data/commands.json`, and add `'alpine'` to the
   `order`/`headers` objects inside `buildDistroMap()` in the template's
   `<script>` section so the map table grows a column.
4. Run `python build.py`.

---

## 5. Why Python instead of just editing index.html?

The old workflow (still fully functional if you'd rather skip Python
entirely — see the git history) had all three datasets embedded as raw JSON
inside one 150KB HTML file. That's fine for reading, but editing it meant
scrolling through a wall of minified JSON to find the entry you wanted, and
one misplaced comma broke the whole page silently.

Now: each dataset is its own readable, pretty-printed JSON file, `build.py`
validates everything before writing output, and the actual page markup
lives once in `templates/site.html.j2` instead of being retyped by hand.
The deployed result is byte-for-byte the same kind of single-file static
site — Python only runs at *build* time, never in the visitor's browser.

## 6. A note on sources

The command data and the curated 18-question scenario set were built from a
general Linux reference compilation, a DevOps-focused study notebook, and
standard documentation. The 250-question Practice Bank was parsed and
auto-categorized from a DevOps Shack Linux scenario interview-prep PDF. If
you spot an inaccuracy or a miscategorized question, fix the relevant entry
in `data/`, rerun `python build.py`, and push.
