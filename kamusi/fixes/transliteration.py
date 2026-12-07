# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for transliterations
"""

__license__ = "GPL-3.0-or-later"

import re

import mwparserfromhell

from kamusi.inline_modifiers import (
    UnbalancedError,
    rewrite_modifiers,
    strip_lang,
)
from kamusi.scripts import is_latin
from kamusi.templates import term_offset

TR_PARAM = re.compile(r"tr(\d+)$")

# Templates where trN is the transliteration of the headword (headN or
# the page title), not of a positional term.
HEADWORD_TR_TEMPLATES = {"head"}


def _fix_inline_tr(s):
    """
    Rename <tr:...> to <t:...> where the head of its own node is Latin.
    """

    def rewrite(head, name, sep, siblings):
        if name != "tr" or not sep or not is_latin(strip_lang(head)):
            return None
        if "t" in siblings or "gloss" in siblings:
            return None
        return "t"

    try:
        return rewrite_modifiers(s, rewrite)
    except UnbalancedError:
        return s


def fix_tr_to_t(text):
    """
    Rename trN to tN in any template where the Nth term is in Latin
    script.
    """
    wikicode = mwparserfromhell.parse(text)

    for template in wikicode.filter_templates():
        if template.name.matches(HEADWORD_TR_TEMPLATES):
            continue
        for param in list(template.params):
            param_name = str(param.name).strip()
            if param_name.isdigit():
                # Positional term (implicit or "2="), may have inline <tr:...>
                value = param.value
                if value.filter_templates() or value.filter_comments():
                    continue
                param.value = _fix_inline_tr(str(value))
                continue

            match = TR_PARAM.match(str(param.name).strip())
            if not match:
                continue
            n = match.group(1)
            term_index = int(n) + term_offset(template.name.strip())
            if not template.has(term_index):
                continue
            term_value = template.get(term_index).value
            if term_value.filter_templates() or term_value.filter_comments():
                continue
            if not is_latin(str(term_value)):
                continue

            raw = str(param.name)
            param.name = raw.replace(raw.strip(), f"t{n}", 1)

    return str(wikicode)
