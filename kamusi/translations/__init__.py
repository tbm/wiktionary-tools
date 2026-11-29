# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Python package for Wiktionary translations
"""

from kamusi.translations.models import (
    TranslationBox,
    TranslationItem,
    TranslationLine,
)
from kamusi.translations.parser import parse_item, parse_line, parse_translations

__all__ = [
    "TranslationBox",
    "TranslationItem",
    "TranslationLine",
    "parse_item",
    "parse_line",
    "parse_translations",
]
