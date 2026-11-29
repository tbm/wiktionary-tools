# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Functions related to translations
"""

from dataclasses import dataclass, field
import re

import mwparserfromhell

T_TEMPLATES = {"t", "t+", "t-", "t+check", "t-check", "tt", "tt+"}
BOX_OPEN = ("{{trans-top", "{{checktrans-top")
BOX_CLOSE = "{{trans-bottom"
LINE_RE = re.compile(r"^(?P<bullets>[*:]+)\s*(?P<lang>[^:{]+?)\s*:\s*(?P<rest>.*)$")


@dataclass
class TranslationItem:
    """
    Data class for one translation item
    """

    lang_code: str
    term: str
    template: str  # "t", "t+", ...
    genders: list[str] = field(default_factory=list)
    tr: str | None = None  # transliteration
    alt: str | None = None
    extra: dict[str, str] = field(default_factory=dict)  # sc, lit, ts, id, ...


@dataclass
class TranslationLine:
    """
    Data class for one translation line, consisting of translation items
    """

    language: str  # "Armenian", "Mandarin"
    level: int  # 1 for "*", 2 for "*:"
    parent: str | None  # "Chinese" for Mandarin
    items: list[TranslationItem]
    raw: str


@dataclass
class TranslationBox:
    """
    Data class for one translation box, consisting of translation lines
    """

    gloss: str | None
    lines: list[TranslationLine]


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
    m = LINE_RE.match(line.strip())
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


def parse_translations(text: str) -> list[TranslationBox]:
    """
    Parse all translation boxes
    """
    boxes: list[TranslationBox] = []
    current: TranslationBox | None = None
    parent: str | None = None

    for line in text.splitlines():
        if line.startswith(BOX_OPEN):
            template = mwparserfromhell.parse(line).filter_templates()[0]
            gloss = str(template.get("1").value).strip() if template.has("1") else None
            current = TranslationBox(gloss, [])
            parent = None
        elif line.startswith(BOX_CLOSE) or not line.strip():
            if current:
                boxes.append(current)
            current = None
        elif current is not None:
            parsed = parse_line(line, parent)
            if parsed:
                if parsed.level == 1:
                    parent = parsed.language
                current.lines.append(parsed)
    if current:  # unclosed box at end of text
        boxes.append(current)
    return boxes
