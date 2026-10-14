"""Text extraction and formatting routines for mock contract clauses."""
from __future__ import annotations

import re

_SECTION_SPLIT_RE = re.compile(
    r"(?=(?:^|\n)\s*(?:ARTICLE\s+\d+|SECTION\s+\d+|Section\s+\d+|EXHIBIT\s+[A-Z]|SCHEDULE\s+[A-Z]|\b\d{1,2}\.\s+[A-Z]))",
    re.IGNORECASE,
)
_MAX_CLAUSE_LENGTH = 3000


def clean_clause_text(text: str) -> str:
    return text.replace("\ufffd", "—").replace("\x00", "")


def format_clause_blocks(raw: str) -> str:
    cleaned = clean_clause_text(raw).strip()
    if not cleaned:
        return ""
    lines = [line.strip() for line in cleaned.split("\n") if line.strip()]
    if not lines:
        return ""

    formatted_blocks: list[str] = []
    for line in lines:
        if re.match(
            r"^(?:ARTICLE\s+\d+|SECTION\s+\d+|Section\s+\d+|\d+\.\d+|\d+\.|\([a-z0-9]+\)|[A-Z\s]{4,}:)",
            line,
        ):
            formatted_blocks.append(line)
        else:
            if formatted_blocks:
                formatted_blocks[-1] += " " + line
            else:
                formatted_blocks.append(line)

    return "\n\n".join(formatted_blocks).strip()


def extract_clause_section(cleaned_full: str, keywords: tuple[str, ...]) -> str | None:
    sections = [s.strip() for s in _SECTION_SPLIT_RE.split(cleaned_full) if s.strip()]

    for s in sections:
        first_line = s.split("\n")[0].lower()
        if "recital" in first_line or "whereas" in first_line:
            continue
        if any(kw in first_line for kw in keywords):
            capped = s[:_MAX_CLAUSE_LENGTH] if len(s) > _MAX_CLAUSE_LENGTH else s
            return format_clause_blocks(capped)

    sub_pattern = re.compile(r"(?=(?:^|\n)\s*(?:\d+\.\d+|\d+\.|\([a-z0-9]+\))\s+)", re.MULTILINE)
    for s in sections:
        first_line = s.split("\n")[0].lower()
        if "recital" in first_line or "whereas" in first_line:
            continue
        subsections = [sub.strip() for sub in sub_pattern.split(s) if sub.strip()]
        for sub in subsections:
            if any(kw in sub.lower() for kw in keywords):
                header = s.split("\n")[0].strip()
                if header and not sub.startswith(header):
                    return format_clause_blocks(header + "\n" + sub)
                return format_clause_blocks(sub)

    for s in sections:
        first_line = s.split("\n")[0].lower()
        if "recital" in first_line or "whereas" in first_line:
            continue
        if any(kw in s.lower() for kw in keywords):
            capped = s[:_MAX_CLAUSE_LENGTH] if len(s) > _MAX_CLAUSE_LENGTH else s
            return format_clause_blocks(capped)

    lower = cleaned_full.lower()
    for kw in keywords:
        idx = lower.find(kw)
        if idx != -1:
            start = max(0, idx - 100)
            end = min(len(cleaned_full), idx + 800)
            return format_clause_blocks(cleaned_full[start:end])

    return None
