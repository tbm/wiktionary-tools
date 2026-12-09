# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes that apply to muliply scopes
"""

__license__ = "GPL-3.0-or-later"

import re

# ")" directly after a template, followed by whitespace, punctuation or end of line
STRAY_PAREN_AFTER_TEMPLATE_RE = re.compile(r"(?<=\}\})\)(?=\s|[.,;:]|$)")


def fix_stray_paren(line):
    """
    Remove a ")" after a template when the line has no "(".
    """
    if "(" in line:
        return line
    return STRAY_PAREN_AFTER_TEMPLATE_RE.sub("", line)
