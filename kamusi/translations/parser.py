# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Functions related to parsing
"""

import re

import mwparserfromhell

from .models import TranslationBox, TranslationItem, TranslationLine

T_TEMPLATES = {"t", "t+", "t-", "t+check", "t-check", "tt", "tt+"}
TRANS_TOP_RE = re.compile(r"\{\{\s*(?:trans-top|checktrans-top)\b")
TRANS_BOTTOM_RE = re.compile(r"(?:\}\})?\{\{\s*(?:trans-bottom)\s*\}\}")
TRANS_MULTI_TRANS_RE = re.compile(r"\{\{\s*multitrans\s*|\s*data=")
TRANS_LINE_RE = re.compile(
    r"^(?P<bullets>[*:]+)\s*(?P<lang>[^:{]+?)\s*:\s*(?P<rest>.*)$"
)


def parse_item(template: mwparserfromhell.nodes.Template) -> TranslationItem:
    """
    Parse one item from a translation line
    """
    name = str(template.name).strip()
    genders, extra = [], {}
    i = 3
    while template.has(str(i)):
        value = str(template.get(str(i)).value).strip()
        if value:
            genders.append(value)
        i += 1
    for p in template.params:
        key = str(p.name).strip()
        if not p.showkey or key.isdigit():
            continue
        extra[key] = str(p.value).strip()
    return TranslationItem(
        lang_code=str(template.get("1").value).strip(),
        term=str(template.get("2").value).strip() if template.has("2") else "",
        template=name,
        genders=genders,
        tr=extra.pop("tr", None),
        alt=extra.pop("alt", None),
        extra=extra,
    )


def parse_line(line: str, parent: str | None) -> TranslationLine | None:
    """
    Parse a translation line from a translation box
    """
    m = TRANS_LINE_RE.match(line.strip())
    if not m:
        return None
    level = len(m["bullets"])
    code = mwparserfromhell.parse(m["rest"])
    items = [
        parse_item(t)
        for t in code.filter_templates(recursive=False)
        if str(t.name).strip() in T_TEMPLATES and t.has("1")
    ]
    return TranslationLine(m["lang"], level, parent if level > 1 else None, items, line)


def parse_translations(
    text: str,
    *,
    unparsed_lines: list[str] | None = None,
) -> list[TranslationBox]:
    """
    Parse all translation boxes
    """
    boxes: list[TranslationBox] = []
    current: TranslationBox | None = None
    parent: str | None = None

    for line in text.splitlines():
        if TRANS_TOP_RE.match(line):
            template = mwparserfromhell.parse(line).filter_templates()[0]
            gloss = str(template.get("1").value).strip() if template.has("1") else None
            current = TranslationBox(gloss, [])
            parent = None
        elif TRANS_BOTTOM_RE.match(line) or not line.strip():
            if current:
                boxes.append(current)
            current = None
        elif current and TRANS_MULTI_TRANS_RE.match(line):
            pass
        elif current and line.strip() == "}}":  # ignore "multitrans" marker
            pass
        elif current is not None:
            parsed = parse_line(line, parent)
            if parsed:
                if parsed.level == 1:
                    parent = parsed.language
                current.lines.append(parsed)
            elif unparsed_lines is not None:
                unparsed_lines.append(line)
    if current:  # unclosed box at end of text
        boxes.append(current)
    return boxes
