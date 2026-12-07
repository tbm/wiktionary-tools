# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Test kamusi.templates functions
"""

__license__ = "GPL-3.0-or-later"

from kamusi.templates import term_offset


# ----------------------------------------------------------------
# term_offset()
# ----------------------------------------------------------------
class TestTermOffset:
    def test_term_offset(self):
        assert term_offset("pl") == 2
        assert term_offset("pseudoloan") == 2
        assert term_offset("pseudo-loan") == 2
        assert term_offset("af") == 1

    def test_term_offset_whitespace(self):
        assert term_offset("pl ") == 2
        assert term_offset(" pl") == 2
        assert term_offset(" pl ") == 2
