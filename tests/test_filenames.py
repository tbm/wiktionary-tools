# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.filenames
"""

__license__ = "GPL-3.0-or-later"

from kamusi.filenames import safe_filename


def test_safe_filename():
    assert safe_filename("a/b\\c\0d") == "a_b_c_d"
