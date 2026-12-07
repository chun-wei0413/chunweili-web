"""Check local links, bilingual page pairs, and WTM benchmark values."""

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from build_layout import LANGUAGES, ROOT, page_paths, render_page


WTM = Path("pages/wtm")
WTM_METRICS = {"hit-top-1", "hit-top-3", "hit-top-10", "first-image-p50", "first-image-p95"}


@dataclass
class Page(HTMLParser):
    path: Path
    language: str = ""
    language_line: int = 1
    ids: dict = field(default_factory=dict)
    links: list = field(default_factory=list)
    switches: list = field(default_factory=list)
    alternates: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    errors: list = field(default_factory=list)
    in_language_nav: bool = False

    def __post_init__(self):
        super().__init__()

    def error(self, line, message):
        self.errors.append(f"{self.path.relative_to(ROOT).as_posix()}:{line}: {message}")

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        line, _ = self.getpos()
        if tag == "html":
            self.language = attrs.get("lang", "")
            self.language_line = line
        if "id" in attrs:
            name = attrs["id"]
            if name in self.ids:
                self.error(line, f'duplicate id "{name}" (first at line {self.ids[name]})')
            else:
                self.ids[name] = line

        for attr in ("href", "src"):
            if attrs.get(attr):
                self.links.append((line, attrs[attr]))

        if tag == "nav" and "language-nav" in (attrs.get("class") or "").split():
            self.in_language_nav = True
        if tag == "a" and self.in_language_nav:
            self.switches.append((line, attrs))
        if tag == "link" and attrs.get("rel") == "alternate" and "hreflang" in attrs:
            self.alternates.append((line, attrs))
        if tag == "meter" and self.path.parent.relative_to(ROOT) == WTM:
            self.read_metric(line, attrs)

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_language_nav = False

    def read_metric(self, line, attrs):
        key = attrs.get("data-metric")
        if key not in WTM_METRICS:
            self.error(line, f"unknown WTM meter data-metric {key!r}")
            return
        if key in self.metrics:
            self.error(line, f'duplicate WTM meter "{key}"')
            return
        try:
            low, high, value = (Decimal(attrs.get(name, default)) for name, default in (
                ("min", "0"), ("max", "1"), ("value", ""),
            ))
            if not all(number.is_finite() for number in (low, high, value)) or not low <= value <= high or low == high:
                raise ValueError
        except (InvalidOperation, TypeError, ValueError):
            self.error(line, f'invalid range or value on WTM meter "{key}"')
            return
        self.metrics[key] = (line, (low, high, value))


def resolve_link(origin, href, site_host):
    """Return the local target and fragment, or None for an external link."""
    url = urlsplit(href)
    if url.netloc and url.hostname != site_host:
        return None
    if url.scheme not in ("", "http", "https") or (url.scheme and not url.netloc):
        return None

    path = unquote(url.path)
    if url.netloc or path.startswith("/"):
        target = ROOT / path.lstrip("/")
    elif path:
        target = origin.parent / path
    else:
        target = origin
    target = target.resolve()
    if target.is_dir():
        target /= "index.html"
    return target, unquote(url.fragment)


def check_language_links(page, links, kind, site_host, expected_language):
    seen = set()
    for line, attrs in links:
        language = attrs.get("hreflang")
        if language not in LANGUAGES or language in seen:
            page.error(line, f"{kind} has invalid or duplicate hreflang {language!r}")
            continue
        seen.add(language)
        target = page.path.with_name(LANGUAGES[language])
        href = attrs.get("href")
        try:
            resolved = resolve_link(page.path, href, site_host) if href else None
        except ValueError:
            resolved = None
        if not resolved or resolved[0] != target or resolved[1]:
            page.error(line, f"{kind} {language} points to {href!r}, expected ./{target.name}")
        if kind == "language switch":
            if attrs.get("lang") != language:
                page.error(line, f'language switch for {language} needs lang="{language}"')
            if (attrs.get("aria-current") == "page") != (language == expected_language):
                page.error(line, f"language switch for {language} has incorrect current-page state")

    for language in LANGUAGES.keys() - seen:
        page.error(page.language_line, f"{kind} is missing {language}")


def check_page(page, pages, site_host):
    expected_language = next(lang for lang, name in LANGUAGES.items() if name == page.path.name)
    if page.language != expected_language:
        page.error(page.language_line, f"expected html lang={expected_language!r}, found {page.language!r}")
    for language, filename in LANGUAGES.items():
        if page.path.with_name(filename) not in pages:
            page.error(page.language_line, f"missing {language} counterpart {filename}")

    check_language_links(page, page.switches, "language switch", site_host, expected_language)
    check_language_links(page, page.alternates, "alternate link", site_host, expected_language)

    for line, href in page.links:
        try:
            resolved = resolve_link(page.path, href, site_host)
        except ValueError:
            page.error(line, f"invalid URL {href!r}")
            continue
        if not resolved:
            continue
        target, fragment = resolved
        if not target.is_relative_to(ROOT) or not target.is_file():
            page.error(line, f"missing local file for {href!r}")
        elif fragment and target in pages and fragment not in pages[target].ids:
            page.error(line, f"missing anchor #{fragment} for {href!r}")

    if page.path.parent.relative_to(ROOT) == WTM:
        for key in sorted(WTM_METRICS - page.metrics.keys()):
            page.error(page.language_line, f'missing WTM meter "{key}"')


def compare_benchmarks(pages):
    chinese = pages.get(ROOT / WTM / LANGUAGES["zh-Hant"])
    english = pages.get(ROOT / WTM / LANGUAGES["en"])
    if not chinese or not english:
        return
    for key in sorted(chinese.metrics.keys() & english.metrics.keys()):
        chinese_line, chinese_values = chinese.metrics[key]
        english_line, english_values = english.metrics[key]
        if english_values != chinese_values:
            english.error(
                english_line,
                f'WTM meter "{key}" differs from index.html:{chinese_line} '
                f"(min, max, value: {', '.join(map(str, english_values))} vs "
                f"{', '.join(map(str, chinese_values))})",
            )


def main():
    site_host = (ROOT / "CNAME").read_text(encoding="utf-8").strip().lower()
    pages = {}
    for path in page_paths():
        source = path.read_text(encoding="utf-8")
        page = Page(path)
        page.feed(source)
        page.close()
        try:
            if render_page(path, source) != source:
                page.error(1, "shared layout is stale; run python scripts/build_layout.py")
        except ValueError as error:
            page.errors.append(str(error))
        pages[path] = page

    for page in pages.values():
        check_page(page, pages, site_host)
    compare_benchmarks(pages)
    errors = [error for page in pages.values() for error in page.errors]
    if errors:
        print("\n".join(errors))
        print(f"Found {len(errors)} issue(s) across {len(pages)} pages.")
        return 1
    print(f"Checked {len(pages)} pages: layouts, language pairs, local links, IDs, and WTM meters passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
