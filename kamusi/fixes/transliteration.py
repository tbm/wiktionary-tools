# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for transliterations
"""

__license__ = "GPL-3.0-or-later"

import re

import mwparserfromhell

from kamusi.scripts import is_latin

TR_PARAM = re.compile(r"tr(\d+)$")
MODIFIER = re.compile(r"<(\w+):[^<>]*>")


def _fix_inline_tr(raw):
    """
    Rename an inline <tr:...> modifier to <t:...> if the term (the text
    before the first "<") is Latin script.
    """
    if "<" not in raw:
        return raw
    head = raw.split("<", 1)[0]
    if not is_latin(head):
        return raw
    mods = [m.group(1) for m in MODIFIER.finditer(raw)]
    if "tr" not in mods:
        return raw
    return raw.replace("<tr:", "<t:", 1)


def fix_tr_to_t(text):
    """
    Rename trN to tN in any template where the Nth term is in Latin
    script.
    """
    wikicode = mwparserfromhell.parse(text)

    for template in wikicode.filter_templates():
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

            # Assumes the language code is param 1, so term N is param N+1
            term_index = int(n) + 1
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
