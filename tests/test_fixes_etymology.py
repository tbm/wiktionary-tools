# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.etymology functions
"""

import pytest

from kamusi.fixes.etymology import fix_ety_remove_from


# ----------------------------------------------------------------
# fix_ety_remove_from()
# ----------------------------------------------------------------
class TestFixEtyRemoveFrom:
    @pytest.mark.parametrize(
        "before, after",
        [
            ("From {{bor+|ast|la|violentus}}.", "{{bor+|ast|la|violentus}}."),
            ("From {{inh+|en|ang|ysel,ysle}}.", "{{inh+|en|ang|ysel,ysle}}."),
        ],
    )
    def test_fix_ety_remove_from(self, before, after):
        """
        Test fix_ety_remove_from()
        """
        assert fix_ety_remove_from(before) == after
