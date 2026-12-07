# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.pos_labels functions
"""

import pytest

from kamusi.fixes.pos_labels import fix_gloss_to_pos


# ----------------------------------------------------------------
# fix_gloss_to_pos()
# ----------------------------------------------------------------
class TestGlossToPos:
    @pytest.mark.parametrize(
        "before, after",
        [
            (
                "{{pre|ki|ka|tr1=diminutive|mũcoroge}}",
                "{{pre|ki|ka|pos1=diminutive|mũcoroge}}",
            ),
            ("{{af|sw|ki-|jino|t2=Diminutive}}", "{{af|sw|ki-|jino|pos2=Diminutive}}"),
        ],
    )
    def test_fix_gloss_to_pos(self, before, after):
        assert fix_gloss_to_pos(before) == after
