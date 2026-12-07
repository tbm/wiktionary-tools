# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Functions for templates
"""

__license__ = "GPL-3.0-or-later"

"""Where the terms start in multi-term templates."""

DEFAULT_TERM_OFFSET = 1

# Templates with more than one leading non-term positional param
# (language codes etc.). Add entries as they are found.
TERM_OFFSET_OVERRIDES = {
    "pseudo-loan": 2,
    "pseudoloan": 2,
    "pl": 2,
}


def term_offset(name):
    """
    Number of leading non-term positional params for a template name,
    so term N is positional param N + offset.
    """
    return TERM_OFFSET_OVERRIDES.get(
        str(name).strip(), DEFAULT_TERM_OFFSET
    )
