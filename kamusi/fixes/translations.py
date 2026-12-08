# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for translations
"""

__license__ = "GPL-3.0-or-later"

import re


def fix_trans_line_spacing(line):
    """
    Fix spacing between the elements of a translation line
    """
    # Add space between elements
    line = line.replace("}},{{", "}}, {{")
    # Remove white space before colon
    line = re.sub(r"([a-z])\s*:\s*\{\{", r"\1: {{", line)
    # Add whitespace after bullet point
    line = re.sub(r"^\*(\w)", r"* \1", line)
    return line
