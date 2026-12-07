"""Regenerate shared layout blocks in the site's checked-in HTML pages."""

import argparse
from html import escape
from pathlib import Path
import posixpath
import re
from string import Template
from textwrap import indent


ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Path(__file__).with_name("templates")
LANGUAGES = {"zh-Hant": "index.html", "en": "index.en.html"}
LABELS = {
    "zh-Hant": {
        "skip": "跳至主要內容", "brand_label": "Frank Li 的個人網站首頁",
        "site_name": "個人網站", "navigation": "主要導覽",
        "home": "主頁", "journal": "研究日誌", "language": "網站語言", "name": "李俊威",
    },
    "en": {
        "skip": "Skip to main content", "brand_label": "Frank Li homepage",
        "site_name": "Personal Website", "navigation": "Main navigation",
        "home": "Home", "journal": "Research Journal", "language": "Language", "name": "Frank Li",
    },
}
CONTACTS = {
    "LinkedIn": "https://www.linkedin.com/in/frank-li-a9569b206",
    "GitHub": "https://github.com/chun-wei0413",
}
FONT_LINKS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&amp;family=Noto+Sans+TC:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
"""
CURRENT = ' aria-current="page"'
JOURNAL = Path("pages/journal")
SKILLS = Path("pages/skills")


def page_paths():
    return sorted(
        path for path in [*ROOT.glob("index*.html"), *(ROOT / "pages").rglob("index*.html")]
        if path.name in LANGUAGES.values()
    )


def relative_url(origin, target):
    path = posixpath.relpath(target.as_posix(), origin.as_posix())
    return path if path.startswith("../") else f"./{path}"


def contact_links():
    return "\n".join(
        f'<a href="{escape(url)}" target="_blank" rel="noreferrer">{escape(name)} ↗</a>'
        for name, url in CONTACTS.items()
    )


def render_blocks(path):
    folder = path.relative_to(ROOT).parent
    language = "en" if path.name == LANGUAGES["en"] else "zh-Hant"
    filename = LANGUAGES[language]
    home = folder == Path(".")
    journal_index = folder == JOURNAL
    in_journal = folder.is_relative_to(JOURNAL)
    landing_page = home or journal_index or folder == SKILLS
    root = "../" * len(folder.parts) or "./"

    home_href = "#home" if home else relative_url(folder, Path(filename))
    if not home and landing_page:
        home_href += "#home"

    labels = {key: escape(value) for key, value in LABELS[language].items()}
    links = contact_links()
    sidebar_bottom = ""
    if landing_page:
        sidebar_bottom = (
            '  <div class="sidebar-bottom">\n'
            f'{indent(links, "    ")}\n'
            f'    <small>© <span id="year">2026</span> {labels["name"]}</small>\n'
            '  </div>\n'
        )

    head = Template((TEMPLATES / "head.html.tmpl").read_text(encoding="utf-8"))
    sidebar = Template((TEMPLATES / "sidebar.html.tmpl").read_text(encoding="utf-8"))
    blocks = {
        "head": head.substitute(root=root, fonts=FONT_LINKS if landing_page else ""),
        "sidebar": sidebar.substitute(
            **labels,
            home_href=home_href,
            journal_href=relative_url(folder, JOURNAL / filename),
            home_active=" active" if home or not (landing_page or in_journal) else "",
            journal_active=" active" if in_journal else "",
            home_current=CURRENT if home else "",
            journal_current=CURRENT if journal_index else "",
            chinese_current=CURRENT if language == "zh-Hant" else "",
            english_current=CURRENT if language == "en" else "",
            sidebar_bottom=sidebar_bottom,
        ),
    }
    if home:
        blocks["mobile contacts"] = links
    return blocks


def render_page(path, source):
    for name, html in render_blocks(path).items():
        marker = re.escape(name)
        pattern = rf"^( *)(<!-- layout:{marker} -->)\n.*?^\1(<!-- /layout:{marker} -->)$"
        matches = list(re.finditer(pattern, source, re.MULTILINE | re.DOTALL))
        if len(matches) != 1:
            raise ValueError(f"{path.relative_to(ROOT)}: expected one generated {name} block")
        match = matches[0]
        spacing, start, end = match.groups()
        block = f"{spacing}{start}\n{indent(html.rstrip(), spacing)}\n{spacing}{end}"
        source = source[:match.start()] + block + source[match.end():]
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report stale blocks without writing")
    args = parser.parse_args()
    updates = {}
    try:
        for path in page_paths():
            raw = path.read_bytes()
            source = raw.decode("utf-8").replace("\r\n", "\n")
            rendered = render_page(path, source)
            if rendered != source:
                newline = "\r\n" if b"\r\n" in raw else "\n"
                updates[path] = rendered.replace("\n", newline).encode("utf-8")
    except ValueError as error:
        parser.exit(1, f"{error}\n")

    for path, content in updates.items():
        if not args.check:
            path.write_bytes(content)
        print(f'{"Stale" if args.check else "Updated"}: {path.relative_to(ROOT)}')
    print(f"{len(updates)} page(s) {'need regeneration' if args.check else 'updated'}.")
    return int(args.check and bool(updates))


if __name__ == "__main__":
    raise SystemExit(main())
