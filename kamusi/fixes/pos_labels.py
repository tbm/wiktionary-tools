# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for position labels
"""

__license__ = "GPL-3.0-or-later"

import re

import mwparserfromhell

POS_LABELS = {
    "augmentative",
    "causative",
    "causative suffix",
    "diminutive",
    "diminutive suffix",
    "infinitive",
    "infinitive suffix",
    "noun",
    "passive",
    "passive and reflexive suffix",
    "passive suffix",
    "pejorative",
    "pejorative suffix",
}

_GLOSS_PARAM = re.compile(r"(t|tr|gloss)(\d*)")


def fix_gloss_to_pos(text):
    """
    Rename t/tN, tr/trN and gloss/glossN to pos/posN when the whole
    value is a known label such as "diminutive".
    """
    code = mwparserfromhell.parse(text)

    for template in code.filter_templates(recursive=True):
        for param in list(template.params):
            raw_name = str(param.name)
            match = _GLOSS_PARAM.fullmatch(raw_name.strip())
            if not match:
                continue
            if not str(param.value).strip().lower() in POS_LABELS:
                continue

            new_name = "pos" + match.group(2)
            # Keep padding around the name
            param.name = raw_name.replace(raw_name.strip(), new_name, 1)

    return str(code)
