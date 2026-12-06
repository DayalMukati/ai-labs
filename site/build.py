"""Build the AI Labs site (docs.dayalmukati.com) with MkDocs Material.

The guides stay in GitBook-flavoured Markdown (so the zip-upload workflow keeps working).
This script converts them into an MkDocs project in _build/:
  home/      -> /               (the AI Labs home page)
  docs/      -> /multimodal-ai/ (the Multimodal AI participant guide)
To add a workshop, add its folder to WORKSHOPS below.
Run:  python site/build.py && mkdocs build -f _build/mkdocs.yml
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_build"
SITE_URL = "https://docs.dayalmukati.com/"
WORKSHOPS = {"multimodal-ai": ("Multimodal AI", ROOT / "docs")}   # slug: (tab title, source folder)


def indent(text):
    return "\n".join(("    " + l) if l.strip() else "" for l in text.strip("\n").split("\n"))


def convert(md, slug=None):
    # {% hint style="x" %} ... {% endhint %}  ->  !!! x
    md = re.sub(r'\{%\s*hint style="(\w+)"\s*%\}\n?(.*?)\n?\{%\s*endhint\s*%\}',
                lambda m: f"!!! {m.group(1)}\n\n{indent(m.group(2))}\n", md, flags=re.S)
    # {% tabs %}{% tab title="t" %} ... {% endtab %}{% endtabs %}  ->  === "t"
    def tabs(m):
        return "\n\n".join(f'=== "{t}"\n\n{indent(body)}'
                           for t, body in re.findall(r'\{%\s*tab title="([^"]*)"\s*%\}\n?(.*?)\{%\s*endtab\s*%\}', m.group(1), re.S)) + "\n"
    md = re.sub(r"\{%\s*tabs\s*%\}(.*?)\{%\s*endtabs\s*%\}", tabs, md, flags=re.S)
    # <details><summary>s</summary> ... </details>  ->  ??? tip "s"
    md = re.sub(r"<details>\s*<summary>(.*?)</summary>\s*(.*?)\s*</details>",
                lambda m: f'??? tip "{m.group(1).strip()}"\n\n{indent(m.group(2))}\n', md, flags=re.S)
    # GitBook keeps images in .gitbook/assets; MkDocs skips dot-folders
    md = md.replace(".gitbook/assets/", "assets/")
    md = re.sub(r"\]\((\.\./)*README\.md", lambda m: "](" + (m.group(1) or "") + "index.md", md)
    # Absolute links to the site -> relative .md links (so they work on any host)
    def site_link(m):
        path = m.group(1).strip("/")
        if slug is not None:                            # only the home page sits at the site root
            return m.group(0)
        return (path + ".md") if "/" in path else (path + "/index.md" if path else "index.md")
    md = re.sub(r"https://docs\.dayalmukati\.com/([\w\-/]*)", site_link, md)
    # GitBook buttons and card tables (used on the home page)
    md = re.sub(r'<a href="([^"]+)" class="button primary">(.*?)</a>', r"[\2](\1){ .md-button .md-button--primary }", md)
    def cards(m):
        out = ['<div class="grid cards" markdown>', ""]
        for row in re.findall(r"<tr>(.*?)</tr>", m.group(0), re.S)[1:]:
            cells = re.findall(r"<td>(.*?)</td>", row, re.S)
            link = re.search(r'href="([^"]+)"', cells[-1]).group(1)
            title = re.sub(r"</?strong>", "", cells[0])
            out += [f"-   **{title}**", "", "    ---", ""]
            for c in cells[1:-1]:                       # every middle cell is a line of the card
                out += [f"    {c}", ""]
            out += [f"    [Open the guide :octicons-arrow-right-24:]({link})", ""]
        return "\n".join(out + ["</div>"])
    md = re.sub(r'<table data-view="cards">.*?</table>', cards, md, flags=re.S)
    return md


def front_matter(md):
    """Drop GitBook front matter; keep its description; hide side panels on GitBook 'landing' pages."""
    m = re.match(r"---\n(.*?)\n---\n", md, re.S)
    if not m:
        return md
    fm, body = m.group(1), md[m.end():]
    out = []
    d = re.search(r"^description:\s*(.+)$", fm, re.M)
    if d:
        out.append(f"description: {d.group(1).strip()}")
    if re.search(r"tableOfContents:\s*\n\s*visible:\s*false", fm):
        out.append("hide:\n  - navigation\n  - toc")
    return ("---\n" + "\n".join(out) + "\n---\n" + body) if out else body


def nav_from_summary(src, slug):
    """GitBook SUMMARY.md ('## Group' + '* [Title](path)') -> MkDocs nav entries."""
    nav, group = [], None
    for line in (src / "SUMMARY.md").read_text().splitlines():
        if line.startswith("## "):
            group = {line[3:].strip(): []}
            nav.append(group)
        elif (m := re.match(r"\s*\*\s*\[(.+?)\]\((.+?)\)", line)):
            path = f"{slug}/" + m.group(2).replace("README.md", "index.md")
            (list(group.values())[0] if group else nav).append({m.group(1): path})
    return nav


def yaml_nav(items, level=1):
    lines = []
    for it in items:
        (k, v), = it.items()
        k = k.replace('"', '\\"')
        if isinstance(v, list):
            lines.append("  " * level + f'- "{k}":')
            lines += yaml_nav(v, level + 1)
        else:
            lines.append("  " * level + f'- "{k}": {v}')
    return lines


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    docs = OUT / "docs"
    docs.mkdir(parents=True)
    (docs / "index.md").write_text(convert(front_matter((ROOT / "home" / "README.md").read_text())))
    nav = [{"Home": "index.md"}]
    for slug, (title, src) in WORKSHOPS.items():
        dest = docs / slug
        for f in src.rglob("*.md"):
            if f.name == "SUMMARY.md":
                continue
            rel = f.relative_to(src)
            if rel.name == "README.md":
                rel = rel.with_name("index.md")
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            (dest / rel).write_text(convert(front_matter(f.read_text()), slug))
        if (src / ".gitbook" / "assets").exists():
            shutil.copytree(src / ".gitbook" / "assets", dest / "assets")
        nav.append({title: nav_from_summary(src, slug)})
    (OUT / "mkdocs.yml").write_text(MKDOCS.format(site_url=SITE_URL, nav="\n".join(yaml_nav(nav, 1))))
    print(f"Built {sum(1 for _ in docs.rglob('*.md'))} pages into {OUT}")


MKDOCS = """site_name: AI Labs
site_url: {site_url}
site_description: Hands-on lab guides for AI workshops
docs_dir: docs
site_dir: site
theme:
  name: material
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.indexes
    - navigation.footer
    - navigation.top
    - search.suggest
    - search.highlight
    - content.code.copy
    - content.tabs.link
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      primary: indigo
      accent: indigo
      toggle: {{icon: material/brightness-7, name: Switch to dark mode}}
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      primary: indigo
      accent: indigo
      toggle: {{icon: material/brightness-4, name: Switch to light mode}}
markdown_extensions:
  - admonition
  - attr_list
  - md_in_html
  - tables
  - def_list
  - toc:
      permalink: true
  - pymdownx.details
  - pymdownx.superfences
  - pymdownx.tabbed:
      alternate_style: true
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - pymdownx.emoji:
      emoji_index: !!python/name:material.extensions.emoji.twemoji
      emoji_generator: !!python/name:material.extensions.emoji.to_svg
nav:
{nav}
"""

if __name__ == "__main__":
    sys.exit(main())
