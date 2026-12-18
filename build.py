"""Build the site into _site/.

Renders every page in src/templates with the data in src/data, copies
static/ alongside it, and writes sitemap.xml.

    pip install -r requirements.txt
    python build.py
"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).parent
SRC = ROOT / "src"
STATIC = ROOT / "static"
OUT = ROOT / "_site"
SITE_URL = "https://owenfugger.ca/"
# Tutoring form ID from formspree.io (the part after /f/ in its endpoint).
# Empty keeps the form switched off and the page out of search results.
FORMSPREE_ID = ""

# Top-level pages: (template, output path, in sitemap)
PAGES = [
    ("index.html", "index.html", True),
    ("about.html", "about.html", True),
    ("projects.html", "projects.html", True),
    ("resume.html", "resume.html", True),
    ("tutoring.html", "tutoring.html", bool(FORMSPREE_ID)),  # indexed once the form works
]


def load_json(name):
    return json.loads((SRC / "data" / name).read_text(encoding="utf-8"))


def page_url(path):
    return SITE_URL + ("" if path == "index.html" else path)


def last_changed(*sources):
    """Date (YYYY-MM-DD) of the last commit touching these files, or None if not committed.

    Used for sitemap lastmod, so search engines only see a page as changed when its content changed.
    """
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", *map(str, sources)],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def main():
    projects = load_json("projects.json")
    env = Environment(
        loader=FileSystemLoader(SRC / "templates"),
        undefined=StrictUndefined,  # a typo in a template fails the build instead of rendering blank
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )

    # ignore_errors: Windows can lock an emptied folder while a local server is running
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(STATIC, OUT, dirs_exist_ok=True)

    sitemap = []  # (url, lastmod)
    templates = SRC / "templates"
    data = SRC / "data" / "projects.json"

    # Fingerprint CSS and JS links (styles.css?v=1a2b3c4d), so browsers fetch the new file after every change
    version = {
        name: hashlib.sha256((STATIC / name).read_bytes()).hexdigest()[:8]
        for name in ("styles.css", "main.js")
    }

    def render(template, path, **context):
        root = "../" * path.count("/")  # relative links work from any folder, and when opened as files
        html = env.get_template(template).render(
            root=root, path=path, url=page_url(path), site_url=SITE_URL, version=version, formspree_id=FORMSPREE_ID, projects=projects, **context
        )
        target = OUT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")

    for template, path, indexed in PAGES:
        render(template, path)
        if indexed:
            sitemap.append((page_url(path), last_changed(templates / template, data)))

    for i, project in enumerate(projects):
        if project["image"]:
            assert (STATIC / project["image"]["src"]).exists(), f"missing image for {project['slug']}"
        path = f"projects/{project['slug']}.html"
        next_project = projects[(i + 1) % len(projects)]
        render(path, path, project=project, next_project=next_project)
        sitemap.append((page_url(path), last_changed(templates / path, data)))

    sitemap.append((SITE_URL + "resume.pdf", last_changed(STATIC / "resume.pdf")))
    urls = "\n".join(
        f"  <url>\n    <loc>{url}</loc>\n" + (f"    <lastmod>{mod}</lastmod>\n" if mod else "") + "  </url>"
        for url, mod in sitemap
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )

    print(f"Built {len(PAGES) + len(projects)} pages into {OUT.name}/")


if __name__ == "__main__":
    main()
