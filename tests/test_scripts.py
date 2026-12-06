# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.scripts
"""

import pytest

from kamusi.scripts import is_latin


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Grub", True),
        ("riks-", True),
        ("rĩ", True),
        ("class 5", True),
        ("最", False),
        ("ל", False),
        ("Ἰωνᾶς", False),
        ("Jonas最", False),  # mixed script
        ("", False),
        ("-", False),  # no letters
        ("123", False),
    ],
)
def test_is_latin(text, expected):
    assert is_latin(text) == expected
