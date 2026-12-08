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


def fix_ety_remove_from(line):
    """
    Remove superfluous "From" before bor+/inh+ templates.
    """
    return FROM_BOR_INH_RE.sub(r"\1", line)
