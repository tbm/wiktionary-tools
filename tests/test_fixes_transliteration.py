# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.transliteration functions
"""

import pytest

from kamusi.fixes.transliteration import fix_tr_to_t


# ----------------------------------------------------------------
# fix_tr_to_t()
# ----------------------------------------------------------------
class TestFixTrToT:
    @pytest.mark.parametrize(
        "before, after",
        [
            (
                "{{prefix|nb|riks-|mål|tr1=national|tr2=language}}",
                "{{prefix|nb|riks-|mål|t1=national|t2=language}}",
            ),
            ("{{prefix|ki|rĩ|tr1=class 5|-rĩa}}", "{{prefix|ki|rĩ|t1=class 5|-rĩa}}"),
            (
                "From {{prefix|io|pos|tr1=after|dineo|tr2=dinner}}.",
                "From {{prefix|io|pos|t1=after|dineo|t2=dinner}}.",
            ),
            # real transliterations are untouched
            (
                "{{prefix|ja|最|長|tr1=sai|t1=most|tr2=chō|t2=leader}}",
                "{{prefix|ja|最|長|tr1=sai|t1=most|tr2=chō|t2=leader}}",
            ),
            (
                "From {{prefix|yi|ל|tr1=le|כּבֿוד|tr2=koved}}.",
                "From {{prefix|yi|ל|tr1=le|כּבֿוד|tr2=koved}}.",
            ),
        ],
    )
    def test_fix_tr_to_t(self, before, after):
        """
        Test fix_tr_to_t()
        """
        assert fix_tr_to_t(before) == after

    @pytest.mark.parametrize(
        "before, after",
        [
            (
                "{{ety|de|:af|Grub<tr:a place name>|-er}}",
                "{{ety|de|:af|Grub<t:a place name>|-er}}",
            ),
            (
                "{{ety|de|:af|Job<tr:job>|Aussicht<tr:prospect>}}",
                "{{ety|de|:af|Job<t:job>|Aussicht<t:prospect>}}",
            ),
            # real transliteration is untouched
            ("{{affix|ja|最<tr:sai>|長}}", "{{affix|ja|最<tr:sai>|長}}"),
            # inline syntax but no "tr"
            (
                "{{ety|de|:af|Band<t:band>|Säge<t:saw>}}",
                "{{ety|de|:af|Band<t:band>|Säge<t:saw>}}",
            ),
        ],
    )
    def test_inline_tr(self, before, after):
        """
        Test fix_tr_to_t() with inline syntax
        """
        assert fix_tr_to_t(before) == after

    @pytest.mark.parametrize(
        "text",
        [
            "{{pl|mk|ota|حمام|tr1=hamam|t1=bathhouse|ـلق|tr2=-lık}}",
            "{{pseudo-loan|tr|fa-cls|ota:اسرار|کَش|tr1=esrâr}}",
        ],
    )
    def test_tr_is_not_renamed(self, text):
        """
        Ensure right offset
        """
        assert fix_tr_to_t(text) == text

    def test_nested_inline_tr(self):
        """
        Test nested inline
        """
        text = "{{ety|pl|:lbor|la:Jonas<ety:uder<grc:Ἰωνᾶς<ety:uder<hbo:יוֹנָה<tr:yonáh>>>>>|text=3|tree=1}}"
        assert fix_tr_to_t(text) == text

    def test_prefix_head(self):
        """
        Test with language prefix on the head
        """
        before = "{{ety|pl|:lbor|la:Jonas<tr:Jonah>}}"
        after = "{{ety|pl|:lbor|la:Jonas<t:Jonah>}}"
        assert fix_tr_to_t(before) == after

    def test_flag_modifier_round_trips(self):
        """
        Test that inline modifiers are not changed
        """
        before = "{{ety|sw|:af|u-<id:noun>|en:Greek<bor>|tree=1|text=+}}"
        assert fix_tr_to_t(before) == before

    def test_flag_alongside_tr(self):
        """
        Test inline modifiers without separator and with "<tr:...>"
        """
        before = "{{ety|sw|:af|Greek<bor><tr:a place>}}"
        after = "{{ety|sw|:af|Greek<bor><t:a place>}}"
        assert fix_tr_to_t(before) == after

    def test_bare_tr_flag_is_not_renamed(self):
        """
        Test for <tr>
        """
        before = "{{ety|sw|:af|Greek<tr>}}"
        assert fix_tr_to_t(before) == before

    def test_tr_as_language_is_not_renamed(self):
        """
        "tr:" can refer to Turkish
        """
        before = "{{ety|es|:bor|el:μπουζούκι<t:bouzouki><ety:uder<tr:bozuk<t:out of order, rotten>>>|text=2|tree=1}}"
        assert fix_tr_to_t(before) == before

    def test_real_tr_next_to_chain_is_still_fixed(self):
        """
        "tr" next to an "ety" chain needs to be fixed
        """
        before = "{{ety|de|:af|Grub<tr:a place name><ety:uder<la:Jonas>>|-er}}"
        after = "{{ety|de|:af|Grub<t:a place name><ety:uder<la:Jonas>>|-er}}"
        assert fix_tr_to_t(before) == after

    def test_head_tr_is_left_alone(self):
        """
        Skip "head" templates since they can contain "tr"
        """
        before = "{{head|fa|interjection|tr1=xexexe|tr2=xxx}}"
        assert fix_tr_to_t(before) == before
