# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Helpers for judging the writing system of a piece of text
"""

__license__ = "GPL-3.0-or-later"


import unicodedata


def is_latin(text):
    """
    True if the text contains letters and all of them are Latin script.

    Digits, spaces, hyphens and other punctuation are ignored, so
    "riks-" and "class 5" count as Latin, while "最" and "-" do not
    (no letters at all).
    """
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and all(
        unicodedata.name(c, "").startswith("LATIN") for c in letters
    )
