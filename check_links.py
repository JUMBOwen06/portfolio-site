"""Check the built site: every local link, image and video in _site/ must exist.

    python build.py
    python check_links.py
"""
import re
import sys
from pathlib import Path

OUT = Path(__file__).parent / "_site"
# href/src/poster values that aren't external (no "scheme:"), without any #anchor or ?query
LOCAL_REF = re.compile(r'(?:href|src|poster)="(?![a-z]+:)([^"#?]+)')


def main():
    broken = []
    for page in sorted(OUT.rglob("*.html")):
        for ref in LOCAL_REF.findall(page.read_text(encoding="utf-8")):
            if not (page.parent / ref).exists():
                broken.append(f"{page.relative_to(OUT)}: {ref}")
    if broken:
        print("Broken links:\n  " + "\n  ".join(broken))
        sys.exit(1)
    print("All local links OK")


if __name__ == "__main__":
    main()
