"""Cuts a README into short plain-text passages that can be searched and quoted."""
from __future__ import annotations

import re

MIN_CHARS, MAX_CHARS = 60, 420
SKIP_HEADINGS = re.compile(
    r"install|quick ?start|getting started|run (it|locally)|usage|prerequisite|contribut|licen[cs]e|table of contents|"
    r"project structure|repository|folder|troubleshoot|acknowledg|references|how to add|deploy your|setup|contact|environment variables|"
    r"future|roadmap|next step|potential|improvement|hyperparameter|evaluation criteria|development history", re.I)
PLACEHOLDER = re.compile(r"\bTBD\b|\[ \]|coming soon|\$\\?[a-z]|\\mathbf|virtual environment|speedup potential|pioneering|:$", re.I)  # plans, blanks, formulas, promises


def plain(text: str) -> str:
    """Markdown and HTML to plain words."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"</?[a-zA-Z][^>]*>|&nbsp;", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[*`]|__|^\s*(?:[-+>]|\d+\.)\s+", "", text, flags=re.M)
    text = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]", "", text)
    return re.sub(r"\s+", " ", text).strip(" |·")


def table_row(header: list[str], line: str) -> str:
    cells = [plain(c) for c in line.strip().strip("|").split("|")]
    named = [f"{name}: {cell}" if name and i else cell for i, (name, cell) in enumerate(zip(header, cells))]
    return ", ".join(part for part in named if part) + "."


def blocks(markdown: str) -> list[tuple[str, str]]:
    """(heading, text) for every paragraph, list and table outside code blocks."""
    markdown = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", markdown, flags=re.S | re.M)
    out, heading, lines = [], "", []

    def flush() -> None:
        nonlocal lines
        if lines and lines[0].lstrip().startswith("|"):
            header = [plain(c) for c in lines[0].strip().strip("|").split("|")]
            rows = [l for l in lines[1:] if not re.fullmatch(r"[\s|:\-]+", l)]
            out.append((heading, " ".join(table_row(header, row) for row in rows)))
        elif lines:
            out.append((heading, plain("\n".join(lines))))
        lines = []

    for line in markdown.splitlines():
        title = re.match(r"#{1,6}\s+(.*)", line)
        if title:
            flush()
            heading = plain(title[1])
        elif not line.strip():
            flush()
        else:
            if lines and line.lstrip().startswith("|") != lines[0].lstrip().startswith("|"):
                flush()
            lines = [*lines, line]
    flush()
    return out


def split(text: str) -> list[str]:
    """Whole sentences, joined until a passage is full."""
    out: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text):
        if out and len(out[-1]) + len(sentence) < MAX_CHARS:
            out[-1] = f"{out[-1]} {sentence}"
        else:
            out.append(sentence)
    return out


def passages_from_readme(markdown: str, repo: str) -> list[dict]:
    found = []
    for heading, text in blocks(markdown):
        if SKIP_HEADINGS.search(heading):
            continue
        found += [{"repo": repo, "heading": heading, "text": t} for t in split(text)]
    return [p for p in found if MIN_CHARS <= len(p["text"]) <= MAX_CHARS * 2 and not PLACEHOLDER.search(p["text"])]
