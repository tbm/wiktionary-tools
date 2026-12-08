# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for translations
"""

__license__ = "GPL-3.0-or-later"

import re


def fix_trans_line_cosmetic(line):
    """
    Fix cosmetic issues in a translation line
    """
    # Remove trailing comma
    line = re.sub(r"\}\} *, *$", "}}", line)
    return line


def fix_trans_line_spacing(line):
    """
    Fix spacing between the elements of a translation line
    """
    # Fix space between elements
    line = line.replace("}},{{", "}}, {{")
    line = re.sub(r"\}\} +,\s*\{\{", "}}, {{", line)
    line = re.sub(r"}}  +{{", "}} {{", line)
    # Remove white space before colon
    line = re.sub(r"([a-z])\s*:\s*\{\{", r"\1: {{", line)
    # Add whitespace after bullet point
    line = re.sub(r"^(\*:*)(\w)", r"\1 \2", line)
    return line


def fix_trans_non_standard_symbols(line):
    """
    Replace non-standard symbols in a translation line
    """
    # Replace non-standard colon
    line = re.sub(r"(\w+)：", r"\1:", line)
    # Replace non-standard commas
    line = re.sub(r"\}\}\s*\N{FULLWIDTH COMMA}", "}},", line)
    line = re.sub(r"\}\}\s*\N{IDEOGRAPHIC COMMA}", "}},", line)
    return line
