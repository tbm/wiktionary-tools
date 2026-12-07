# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.templates functions
"""

from pathlib import Path

import pytest

from kamusi.fixes.templates import convert_inline_params, convert_prefix_to_affix

DATA = Path(__file__).parent / "data" / "fixes" / "templates"


# ----------------------------------------------------------------
# convert_inline_params()
# ----------------------------------------------------------------
class TestConvertInlineParams:  # pylint: disable=too-many-public-methods
    def test_convert_inline_params_basic(self):
        """
        Basic test of convert_inline_params()
        """
        before = "{{af|sw|m-|pika|alt2=-pika|-aji}}"
        after = "{{af|sw|m-|pika<alt:-pika>|-aji}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_param_order(self):
        """
        Test convert_inline_params(): ensure param order doesn't matter
        """
        before = "{{af|sw|m-|pika|-aji|alt2=-pika}}"
        after = "{{af|sw|m-|pika<alt:-pika>|-aji}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_suffixusex(self):
        """
        Test convert_inline_params(): test suffixusex
        """
        before = "{{suffixusex|sw|vaa|alt1=-vaa|t1=to wear|valisha|alt2=-valisha}}"
        after = "{{suffixusex|sw|vaa<alt:-vaa><t:to wear>|valisha<alt:-valisha>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_alter(self):
        """
        Test convert_inline_params(): test alter
        """
        before = "{{alter|sw|rundika|alt1=-rundika}}"
        after = "{{alter|sw|rundika<alt:-rundika>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_syn(self):
        """
        Test convert_inline_params(): test syn
        """
        before = "{{syn|sw|a|b|qq1=aa|qq2=bb}}"
        after = "{{syn|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_lit(self):
        """
        Test convert_inline_params(): test &lit - inline syntax not supported
        """
        before = "{{&lit|sw|juu|a|alt2=ya}}"
        assert convert_inline_params(before) == before

    def test_convert_inline_params_sw_der(self):
        """
        Test convert_inline_params(): test sw-der - don't convert
        """
        before = "{{sw-der|a|b|c|nom1=foo|nom2=bar}}"
        assert convert_inline_params(before) == before

    def test_head_not_converted_to_inline(self):
        """
        Test convert_inline_params(): test head - don't convert
        """
        before = "{{head|fa|interjection|tr1=xexexe|tr2=xxx}}"
        assert convert_inline_params(before) == before

    def test_convert_inline_params_unnumbered_reduplication(self):
        """
        Test convert_inline_params(): test reduplication with unnumbered parameter
        """
        before = "{{reduplication|sw|foka|alt=-foka|gloss=to rap}}"
        after = "{{reduplication|sw|foka<alt:-foka><t:to rap>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_rdp(self):
        """
        Test convert_inline_params(): test rdp with unnumbered parameter
        """
        before = "{{rdp|sw|foka|alt=-foka|gloss=to rap}}"
        after = "{{rdp|sw|foka<alt:-foka><t:to rap>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_coordinate_terms(self):
        """
        Test convert_inline_params(): test coordinate terms with unnumbered parameter
        """
        before = "{{coordinate terms|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{coordinate terms|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_coo(self):
        """
        Test convert_inline_params(): test coo with unnumbered parameter
        """
        before = "{{coo|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{coo|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_coord(self):
        """
        Test convert_inline_params(): test coord with unnumbered parameter
        """
        before = "{{coord|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{coord|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_cot(self):
        """
        Test convert_inline_params(): test cot with unnumbered parameter
        """
        before = "{{cot|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{cot|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_redup(self):
        """
        Test convert_inline_params(): test redup with unnumbered parameter
        """
        before = "{{redup|sw|foka|alt=-foka|gloss=to rap}}"
        after = "{{redup|sw|foka<alt:-foka><t:to rap>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_synonyms(self):
        """
        Test convert_inline_params(): test synonyms with unnumbered parameter
        """
        before = "{{synonyms|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{synonyms|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_syn(self):
        """
        Test convert_inline_params(): test syn with unnumbered parameter
        """
        before = "{{syn|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{syn|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_antonyms(self):
        """
        Test convert_inline_params(): test antonyms with unnumbered parameter
        """
        before = "{{antonyms|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{antonyms|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_antonym(self):
        """
        Test convert_inline_params(): test ant with unnumbered parameter
        """
        before = "{{antonym|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{antonym|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_unnumbered_ant(self):
        """
        Test convert_inline_params(): test ant with unnumbered parameter
        """
        before = "{{ant|sw|a|b|qq=aa|qq2=bb}}"
        after = "{{ant|sw|a<qq:aa>|b<qq:bb>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_gloss(self):
        """
        Test convert_inline_params(): test gloss -> t
        """
        before = "{{af|sw|m-|pika|alt2=-pika|gloss2=to cook}}"
        after = "{{af|sw|m-|pika<alt:-pika><t:to cook>}}"
        assert convert_inline_params(before) == after

    def test_convert_inline_params_from_files(self):
        """
        Test convert_inline_params(): compare before and after from files
        """
        test_dir = DATA / "convert_inline_params"
        for path in test_dir.glob("before/*"):
            before = path.read_text(encoding="utf-8")
            after = (test_dir / "after" / path.stem).read_text(encoding="utf-8")
            assert convert_inline_params(before) == after

    @pytest.mark.parametrize(
        "before, after",
        [
            (
                "{{ af|sw|m-|pika|alt2=-pika|-aji}}",
                "{{ af|sw|m-|pika<alt:-pika>|-aji}}",
            ),
        ],
    )
    def test_convert_inline_params_template_whitespace(self, before, after):
        """
        Ensure convert_inline_params() works if the template name has whitespace
        """
        assert convert_inline_params(before) == after

    def test_pl_offset(self):
        """
        Ensure correct offset
        """
        before = "{{pl|mk|ota|حمام|tr1=hamam|t1=bathhouse|ـلق|tr2=-lık}}"
        after = "{{pl|mk|ota|حمام<tr:hamam><t:bathhouse>|ـلق<tr:-lık>}}"
        assert convert_inline_params(before) == after


# ----------------------------------------------------------------
# convert_prefix_to_affix()
# ----------------------------------------------------------------
class TestConvertPrefixToAffix:

    @pytest.mark.parametrize(
        "before, after",
        [
            ("{{prefix|sw|u|pana}}", "{{affix|sw|u-|pana}}"),
            ("{{prefix|sw|ki|soma|t2=to read}}", "{{affix|sw|ki-|soma|t2=to read}}"),
            ("{{prefix|en|un|happy}}", "{{affix|en|un-|happy}}"),
        ],
    )
    def test_convert_prefix_to_affix_basic(self, before, after):
        """
        Basic test of convert_prefix_to_affix()
        """
        assert convert_prefix_to_affix(before) == after

    @pytest.mark.parametrize(
        "text",
        ["{{suffix|en|do|er}}", "no templates here"],
    )
    def test_convert_prefix_to_affix_dont_touch_other_templates(self, text):
        """
        Ensure other templates are untouched
        """
        assert convert_prefix_to_affix(text) == text

    @pytest.mark.parametrize(
        "before, after",
        [
            ("{{prefix|sw|u|pana}}", "{{affix|sw|u-|pana}}"),
            ("{{prefix|sw|ki|soma|t2=to read}}", "{{affix|sw|ki-|soma|t2=to read}}"),
            ("{{prefix|en|un|happy}}", "{{affix|en|un-|happy}}"),
        ],
    )
    def test_convert_prefix_to_affix_template_whitespace(self, before, after):
        """
        Ensure convert_prefix_to_affix() works if the template name has whitespace
        """
        assert convert_prefix_to_affix(before) == after

    @pytest.mark.parametrize(
        "before, after",
        [
            ("{{prefix|en|un|do|alt1=un}}", "{{affix|en|un-|do|alt1=un-}}"),
            ("{{pre|en|en|alt1=em|plumed}}", "{{af|en|en-|alt1=em-|plumed}}"),
            ("{{pre|en|ot|alt1=oto-|cadherin}}", "{{af|en|ot-|alt1=oto-|cadherin}}"),
        ],
    )
    def test_convert_prefix_to_affix_alt1_hyphen(self, before, after):
        """
        Ensure convert_prefix_to_affix() adds a hyphen to alt1 when needed
        """
        assert convert_prefix_to_affix(before) == after

    @pytest.mark.parametrize(
        "before, after",
        [
            (
                "From {{prefix|yi|ל|tr1=le|כּבֿוד|tr2=koved}}.",
                "From {{affix|yi|ל-|tr1=le-|כּבֿוד|tr2=koved}}.",
            ),
            (
                "{{pre|ja|最|長|tr1=sai|t1=most|tr2=chō|t2=leader}}",
                "{{af|ja|最-|長|tr1=sai-|t1=most|tr2=chō|t2=leader}}",
            ),
        ],
    )
    def test_convert_prefix_to_affix_tr1_hyphen(self, before, after):
        """
        Ensure convert_prefix_to_affix() adds a hyphen to tr1 when needed
        """
        assert convert_prefix_to_affix(before) == after

    @pytest.mark.parametrize(
        "before, after",
        [
            ("{{prefix|1=en|2=un|3=do}}", "{{affix|1=en|2=un-|3=do}}"),
            ("{{prefix|en|2=un|3=do}}", "{{affix|en|2=un-|3=do}}"),
        ],
    )
    def test_numbered_params(self, before, after):
        """
        Test numbered parameters
        """
        assert convert_prefix_to_affix(before) == after

    @pytest.mark.parametrize(
        "before, after",
        [
            ("{{ prefix |en|un|do}}", "{{ affix |en|un-|do}}"),
            ("{{pre |en|un|do}}", "{{af |en|un-|do}}"),
            ("{{ pre|en|un|do}}", "{{ af|en|un-|do}}"),
        ],
    )
    def test_whitespace_preserved_template_name(self, before, after):
        assert convert_prefix_to_affix(before) == after

    @pytest.mark.parametrize(
        "before, after",
        [
            ("{{prefix|en| un |do}}", "{{affix|en| un- |do}}"),
            ("{{prefix|en|un|do|alt1 = un}}", "{{affix|en|un-|do|alt1 = un-}}"),
        ],
    )
    def test_whitespace_preserved_param(self, before, after):
        assert convert_prefix_to_affix(before) == after
