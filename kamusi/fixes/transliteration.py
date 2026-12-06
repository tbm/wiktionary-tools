# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for transliterations
"""

__license__ = "GPL-3.0-or-later"

import re
import unicodedata

import mwparserfromhell

TR_PARAM = re.compile(r"tr(\d+)$")


def _is_latin(text):
    """
    True if the text has letters and all of them are Latin script.
    """
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and all(
        unicodedata.name(c, "").startswith("LATIN") for c in letters
    )


def fix_tr_to_t(text):
    """
    Rename trN to tN in any template where the Nth term is in Latin
    script.
    """
    wikicode = mwparserfromhell.parse(text)

    for template in wikicode.filter_templates():
        for param in list(template.params):
            match = TR_PARAM.match(str(param.name).strip())
            if not match:
                continue
            n = match.group(1)

            # Assumes the language code is param 1, so term N is param N+1
            term_index = int(n) + 1
            if not template.has(term_index):
                continue
            term_value = template.get(term_index).value
            if term_value.filter_templates() or term_value.filter_comments():
                continue
            if not _is_latin(str(term_value)):
                continue

            raw = str(param.name)
            param.name = raw.replace(raw.strip(), f"t{n}", 1)

    return str(wikicode)
