# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Translation models
"""

from dataclasses import dataclass, field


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
