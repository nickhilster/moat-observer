"""Deterministic text extraction for bounded HTML and plain text."""

from __future__ import annotations

import re
from difflib import SequenceMatcher
from html.parser import HTMLParser

_BLOCKS = {
    "p",
    "div",
    "section",
    "article",
    "main",
    "li",
    "ul",
    "ol",
    "tr",
    "td",
    "th",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "br",
    "pre",
    "blockquote",
}
_SKIP = {"head", "script", "style", "nav", "header", "footer", "noscript", "template"}
_VOID = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
_VOLATILE = re.compile(
    r"^(?:last updated|last checked|generated at):\s*"
    r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})?)?$",
    re.IGNORECASE,
)


class SectionParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.all_text: list[str] = []
        self.main_text: list[str] = []
        self.has_main = False

    def emit(self, text: str) -> None:
        if any(tag in _SKIP for tag in self.stack):
            return
        self.all_text.append(text)
        if any(tag in {"main", "article"} for tag in self.stack):
            self.main_text.append(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if len(self.stack) >= 128:
            raise ValueError("HTML nesting limit exceeded")
        if tag in _BLOCKS:
            self.emit("\n")
        if tag not in _VOID:
            self.stack.append(tag)
        if tag in {"main", "article"} and not any(t in _SKIP for t in self.stack):
            self.has_main = True

    def handle_endtag(self, tag: str) -> None:
        if tag in _BLOCKS:
            self.emit("\n")
        if tag in self.stack:
            index = len(self.stack) - 1 - self.stack[::-1].index(tag)
            del self.stack[index:]

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        self.emit(re.sub(r"\s+", " ", data))


def normalize(content: str, content_type: str) -> str:
    if content_type in {"text/html", "application/xhtml+xml"}:
        parser = SectionParser()
        parser.feed(content)
        parser.close()
        content = "".join(parser.main_text if parser.has_main else parser.all_text)
    elif content_type != "text/plain":
        raise ValueError("unsupported content type")
    lines = [re.sub(r"\s+", " ", line).strip() for line in content.splitlines()]
    lines = [line for line in lines if line and not _VOLATILE.fullmatch(line)]
    if len(lines) > 4000 or any(len(line) > 4096 for line in lines):
        raise ValueError("normalized text limit exceeded")
    return "\n".join(lines)


def compare(before: str, after: str) -> list[dict]:
    """Return line changes with one-based, inclusive start/exclusive end locators."""
    old, new = before.splitlines(), after.splitlines()
    result = []
    for tag, i, j, k, m in SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag != "equal":
            result.append(
                {
                    "kind": tag,
                    "before": {"start": i + 1, "end": j + 1, "lines": old[i:j]},
                    "after": {"start": k + 1, "end": m + 1, "lines": new[k:m]},
                }
            )
    return result
