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


ALERTS = {"NOTE": "note", "TIP": "tip", "IMPORTANT": 'success "Important"', "WARNING": "warning", "CAUTION": "danger"}


def convert(md, slug=None):
    # GitHub-style alerts:  > [!NOTE] ...  ->  !!! note
    def alert(m):
        body = re.sub(r"^> ?", "", m.group(2), flags=re.M)
        return f"!!! {ALERTS[m.group(1)]}\n\n{indent(body)}\n"
    md = re.sub(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*\n((?:>.*(?:\n|$))*)", alert, md, flags=re.M)
    # Code fences labelled with a file:  ```ts full="skills/see.ts"  ->  ```ts title="skills/see.ts"
    md = re.sub(r'^(\s*```\w+)\s+\w+="([^"]+)"[^\n]*$', r'\1 title="\2"', md, flags=re.M)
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
                lambda m: f'??? tip "{summary_md(m.group(1))}"\n\n{indent(m.group(2))}\n', md, flags=re.S)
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


def summary_md(html):
    t = re.sub(r"</?(b|strong)>", "**", html.strip())
    t = re.sub(r"</?code>", "`", t)
    return re.sub(r"<[^>]+>", "", t).replace('"', "'")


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
    home = convert(front_matter((ROOT / "home" / "README.md").read_text()))
    home = re.sub(r"^# (.+)$", r'<p class="eyebrow">Hands-on AI workshops</p>\n\n# \1', home, count=1, flags=re.M)
    (docs / "index.md").write_text(home)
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
        for f in src.rglob("*"):
            if f.is_file() and f.suffix != ".md":
                rel = f.relative_to(src)
                if rel.parts[:2] == (".gitbook", "assets"):     # GitBook's hidden asset folder
                    rel = Path("assets", *rel.parts[2:])
                elif rel.name.startswith(".") or any(p.startswith(".") for p in rel.parts):
                    continue
                (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest / rel)
        nav.append({title: nav_from_summary(src, slug)})
    (docs / "assets").mkdir(exist_ok=True)
    (docs / "assets" / "extra.css").write_text(EXTRA_CSS)
    (docs / "assets" / "logo.svg").write_text(LOGO_SVG)
    (OUT / "mkdocs.yml").write_text(MKDOCS.format(site_url=SITE_URL, nav="\n".join(yaml_nav(nav, 1))))
    print(f"Built {sum(1 for _ in docs.rglob('*.md'))} pages into {OUT}")


MKDOCS = """site_name: AI Labs
site_url: {site_url}
site_description: Hands-on lab guides for AI workshops
docs_dir: docs
site_dir: site
theme:
  name: material
  logo: assets/logo.svg
  favicon: assets/logo.svg
  font:
    text: Geist
    code: Geist Mono
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.indexes
    - navigation.footer
    - navigation.top
    - navigation.instant
    - toc.follow
    - search.suggest
    - search.highlight
    - content.code.copy
    - content.tabs.link
  palette:
    - scheme: default
      primary: custom
      accent: custom
      toggle: {{icon: material/weather-night, name: Switch to dark mode}}
    - scheme: slate
      primary: custom
      accent: custom
      toggle: {{icon: material/weather-sunny, name: Switch to light mode}}
extra_css:
  - assets/extra.css
extra:
  generator: false
copyright: <a href="https://www.dayalmukati.com/">Dayal Mukati</a> · AI Labs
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
LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5B21B6"/><stop offset="1" stop-color="#7C3AED"/></linearGradient></defs><rect width="64" height="64" rx="14" fill="url(#g)"/><text x="32" y="42" text-anchor="middle" font-family="Geist, Inter, Arial, sans-serif" font-size="26" font-weight="700" fill="#fff">AI</text></svg>
"""

# Look and feel: dayalmukati.com brand (Geist, violet, off-white) with a GitBook-style layout.
EXTRA_CSS = """
:root, [data-md-color-scheme="default"] {
  --brand: #5B21B6; --brand-2: #7C3AED; --ink: #16141C; --muted: #5F5A6B; --line: #ECE8F3;
  --md-primary-fg-color: #5B21B6; --md-primary-fg-color--light: #7C3AED; --md-primary-fg-color--dark: #4C1D95;
  --md-primary-bg-color: #16141C; --md-accent-fg-color: #7C3AED;
  --md-default-bg-color: #FAF9FC; --md-default-fg-color: #16141C;
  --md-typeset-color: #16141C; --md-typeset-a-color: #5B21B6;
  --md-code-bg-color: #F3F0F9; --md-footer-bg-color: #FFFFFF; --md-footer-fg-color: #16141C;
  --md-footer-fg-color--light: #5F5A6B; --md-footer-fg-color--lighter: #8C869A;
}
[data-md-color-scheme="slate"] {
  --brand: #A78BFA; --brand-2: #8B5CF6; --ink: #EDEAF5; --muted: #A9A3B8; --line: #2A2533;
  --md-hue: 265; --md-primary-fg-color: #A78BFA; --md-primary-fg-color--light: #C4B5FD; --md-primary-fg-color--dark: #7C3AED;
  --md-primary-bg-color: #EDEAF5; --md-accent-fg-color: #C4B5FD;
  --md-default-bg-color: #121016; --md-typeset-a-color: #C4B5FD; --md-code-bg-color: #1C1923;
  --md-footer-bg-color: #121016; --md-footer-fg-color: #EDEAF5;
}
body { -webkit-font-smoothing: antialiased; }
.md-typeset { font-size: .82rem; line-height: 1.7; }

/* Header and tabs: white bar with a hairline, like GitBook */
.md-header { background: color-mix(in srgb, var(--md-default-bg-color) 88%, transparent); color: var(--ink);
  backdrop-filter: saturate(180%) blur(10px); box-shadow: none; border-bottom: 1px solid var(--line); }
.md-header__title { font-weight: 700; letter-spacing: -.01em; }
.md-header__button.md-logo img { height: 1.6rem; width: 1.6rem; }
.md-tabs { background: var(--md-default-bg-color); color: var(--muted); border-bottom: 1px solid var(--line); }
.md-tabs__link { font-size: .74rem; font-weight: 500; opacity: 1; margin-top: .55rem; }
.md-tabs__item { height: 2.6rem; }
.md-tabs__item--active .md-tabs__link { color: var(--brand); font-weight: 600; }
.md-tabs__item--active { box-shadow: inset 0 -2px 0 var(--brand); }
.md-search__form { border-radius: 999px; background: var(--md-default-bg-color); border: 1px solid var(--line); }
.md-search__input { border-radius: 999px; color: var(--ink); }
.md-search__input::placeholder, .md-search__icon { color: var(--muted); }

/* Sidebar navigation */
.md-nav { font-size: .72rem; }
.md-nav__item--section > .md-nav__link { text-transform: uppercase; letter-spacing: .12em; font-size: .62rem; font-weight: 600; color: var(--muted); }
.md-nav__link--active, .md-nav__link:hover { color: var(--brand) !important; }
.md-nav__link--active { font-weight: 600; }

/* Headings */
.md-typeset h1 { font-weight: 700; letter-spacing: -.035em; color: var(--ink); font-size: 2.1em; margin-bottom: .6em; }
.md-typeset h2 { font-weight: 650; letter-spacing: -.02em; color: var(--ink); margin-top: 1.8em; }
.md-typeset h3 { font-weight: 600; letter-spacing: -.01em; }
.md-typeset .eyebrow { color: var(--brand); text-transform: uppercase; letter-spacing: .2em; font-size: .7rem; font-weight: 600; margin: 0 0 .4rem; }
.md-typeset a { text-decoration: none; font-weight: 500; }
.md-typeset a:hover { text-decoration: underline; text-underline-offset: 3px; }

/* Buttons: pill with the brand gradient */
.md-typeset .md-button { border-radius: 999px; padding: .55em 1.5em; font-weight: 600; border: 1.5px solid var(--brand); color: var(--brand); }
.md-typeset .md-button--primary { background: linear-gradient(135deg, #5B21B6, #7C3AED); border: 0; color: #fff !important; box-shadow: 0 6px 18px rgba(91,33,182,.25); }
.md-typeset .md-button:hover { filter: brightness(1.08); text-decoration: none; }

/* Cards */
.md-typeset .grid.cards > ul > li { border-radius: 16px; border: 1px solid var(--line); background: var(--md-default-bg-color); padding: 1.1rem 1.2rem; transition: border-color .15s, box-shadow .15s, transform .15s; }
.md-typeset .grid.cards > ul > li:hover { border-color: var(--brand-2); box-shadow: 0 10px 30px rgba(91,33,182,.12); transform: translateY(-2px); }
.md-typeset .grid.cards > ul > li > hr { border-color: var(--line); }

/* Hints (admonitions): soft tinted panels with a coloured edge, like GitBook */
.md-typeset .admonition, .md-typeset details { --tint: #3B82F6; border-radius: 12px; border: 0; border-left: 3px solid var(--tint);
  box-shadow: none; font-size: .78rem; background: color-mix(in srgb, var(--tint) 8%, var(--md-default-bg-color)); }
.md-typeset .admonition.info, .md-typeset .admonition.note { --tint: #3B82F6; }
.md-typeset .admonition.success { --tint: #16A34A; }
.md-typeset .admonition.note { --tint: #3B82F6; }
.md-typeset .admonition.tip { --tint: #7C3AED; }
.md-typeset .admonition.warning { --tint: #D97706; }
.md-typeset .admonition.danger { --tint: #DC2626; }
.md-typeset details.tip { --tint: #7C3AED; }
.md-typeset .admonition-title, .md-typeset summary { background: transparent !important; font-weight: 600; color: var(--ink); }
.md-typeset .admonition-title::before, .md-typeset summary::before { background-color: var(--tint) !important; }
.md-typeset summary::after { color: var(--tint); }
.md-typeset .admonition, .md-typeset details { border-left-color: var(--tint) !important; }

/* GitBook-style tables often have an empty header row; hide it */
.md-typeset table:not([class]) thead:not(:has(th:not(:empty))) { display: none; }

/* Page subtitle (first quote under the title), like a GitBook page description */
.md-typeset > blockquote:first-of-type { border: 0; padding: 0; margin: -.2em 0 1.4em; color: var(--muted); font-size: 1.08em; }
.md-typeset blockquote { border-left: 3px solid color-mix(in srgb, var(--brand) 40%, transparent); color: var(--muted); }

/* Tables, code, tabs */
.md-typeset table:not([class]) { border-radius: 12px; border: 1px solid var(--line); box-shadow: none; font-size: .74rem; }
.md-typeset table:not([class]) th { background: color-mix(in srgb, var(--brand) 6%, var(--md-default-bg-color)); font-weight: 600; }
.md-typeset pre > code, .md-typeset .highlight { border-radius: 12px; }
.md-typeset code { border-radius: 6px; }
.md-typeset .tabbed-labels > label { font-weight: 600; }
.md-typeset img { border-radius: 12px; border: 1px solid var(--line); }

/* Footer */
.md-footer, .md-footer-meta { background: var(--md-footer-bg-color); border-top: 1px solid var(--line); }
.md-footer-meta { background: var(--md-footer-bg-color); }
.md-copyright { color: var(--muted); }
.md-copyright a { color: var(--brand); }
"""


if __name__ == "__main__":
    sys.exit(main())
