# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Helpers for turning page titles into filenames.
"""

__license__ = "GPL-3.0-or-later"


def safe_filename(title):
    """
    Replace certain characters in the title to form a filename
    """
    return title.replace("/", "_").replace("\\", "_").replace("\0", "_")
