# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for etymology
"""

__license__ = "GPL-3.0-or-later"

import re

# "From {{bor+|...}}" / "From {{inh+|...}}": these templates already
# print "Borrowed from" / "Inherited from".
FROM_BOR_INH_RE = re.compile(r"\bFrom (\{\{\s*(?:bor|inh)\+)")

DOUBLE_PERIOD_RE = re.compile(r"(?<=\}\})\.\.(?!\.)")


def fix_ety_remove_from(line):
    """
    Remove superfluous "From" before bor+/inh+ templates.
    """
    return FROM_BOR_INH_RE.sub(r"\1", line)


def fix_ety_double_period(block):
    """
    Replace ".." with "." (an ellipsis "..." is left alone).
    """
    return DOUBLE_PERIOD_RE.sub(".", block)


COSMETIC_FIXES = (fix_ety_double_period,)


def fix_ety_cosmetic(block):
    """
    Apply the safe, purely cosmetic etymology fixes in order.
    """
    for fix in COSMETIC_FIXES:
        line = fix(block)
    return block
