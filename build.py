#!/usr/bin/env python3
"""
build.py — generates the final index.html for nixref from the data files
in data/ and the template in templates/site.html.j2.

Usage:
    python build.py

No arguments, no config. Run it after editing anything in data/*.json,
then commit + push both the data files and the regenerated index.html.
"""
import json
import sys
from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader
except ImportError:
    sys.exit(
        "Missing dependency: jinja2\n"
        "Install it with:  pip install -r requirements.txt"
    )

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
TEMPLATES_DIR = ROOT / "templates"
OUTPUT_FILE = ROOT / "index.html"

REQUIRED_COMMAND_FIELDS = {
    "id", "category", "title", "summary", "when",
    "examples", "alternatives", "universal", "variants",
}
REQUIRED_SCENARIO_FIELDS = {"id", "level", "question", "answer", "code"}
REQUIRED_PRACTICE_FIELDS = {"id", "category", "question", "answer", "code"}
VALID_LEVELS = {"Basic", "Intermediate", "Advanced", "Real-World Scenario"}
VALID_DISTROS = {"debian", "redhat", "arch", "suse"}


def load_json(filename):
    path = DATA_DIR / filename
    if not path.exists():
        sys.exit(f"Missing data file: {path}")
    with open(path, encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            sys.exit(f"Invalid JSON in {path}: {e}")


def validate_commands(commands):
    seen_ids = set()
    for i, cmd in enumerate(commands):
        missing = REQUIRED_COMMAND_FIELDS - cmd.keys()
        if missing:
            sys.exit(f"commands.json entry #{i} ({cmd.get('id', '?')}) missing fields: {missing}")
        if cmd["id"] in seen_ids:
            sys.exit(f"commands.json has a duplicate id: {cmd['id']}")
        seen_ids.add(cmd["id"])
        if not cmd["universal"]:
            bad = [v["distro"] for v in cmd["variants"] if v.get("distro") not in VALID_DISTROS]
            if bad:
                sys.exit(f"commands.json entry {cmd['id']} has invalid distro value(s): {bad}")


def validate_scenarios(scenarios):
    seen_ids = set()
    for i, s in enumerate(scenarios):
        missing = REQUIRED_SCENARIO_FIELDS - s.keys()
        if missing:
            sys.exit(f"scenarios.json entry #{i} ({s.get('id', '?')}) missing fields: {missing}")
        if s["id"] in seen_ids:
            sys.exit(f"scenarios.json has a duplicate id: {s['id']}")
        seen_ids.add(s["id"])
        if s["level"] not in VALID_LEVELS:
            sys.exit(f"scenarios.json entry {s['id']} has invalid level: {s['level']!r}")


def validate_practice(practice):
    seen_ids = set()
    for i, p in enumerate(practice):
        missing = REQUIRED_PRACTICE_FIELDS - p.keys()
        if missing:
            sys.exit(f"practice.json entry #{i} ({p.get('id', '?')}) missing fields: {missing}")
        if p["id"] in seen_ids:
            sys.exit(f"practice.json has a duplicate id: {p['id']}")
        seen_ids.add(p["id"])


def main():
    commands = load_json("commands.json")
    scenarios = load_json("scenarios.json")
    practice = load_json("practice.json")

    validate_commands(commands)
    validate_scenarios(scenarios)
    validate_practice(practice)

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=False,  # the template's own JS handles HTML-escaping of user-visible text
    )
    template = env.get_template("site.html.j2")

    html = template.render(
        commands_json=json.dumps(commands, ensure_ascii=False),
        scenarios_json=json.dumps(scenarios, ensure_ascii=False),
        practice_json=json.dumps(practice, ensure_ascii=False),
        practice_count=len(practice),
    )

    OUTPUT_FILE.write_text(html, encoding="utf-8")

    print(f"Built {OUTPUT_FILE.name}")
    print(f"  {len(commands)} commands  ({sum(1 for c in commands if not c['universal'])} distro-specific)")
    print(f"  {len(scenarios)} curated scenarios")
    print(f"  {len(practice)} practice-bank questions")
    print(f"  -> {OUTPUT_FILE} ({OUTPUT_FILE.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
