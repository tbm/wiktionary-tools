# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.translations
"""

import mwparserfromhell
import pytest

from kamusi.translations import (
    TranslationBox,
    TranslationItem,
    TranslationLine,
    parse_item,
    parse_line,
    parse_translations,
)


def template(wikitext: str) -> mwparserfromhell.nodes.Template:
    """
    Parse a single template string into a mwparserfromhell Template
    """
    return mwparserfromhell.parse(wikitext).filter_templates()[0]


DODECAHEDRON = """\
{{trans-top|a polyhedron with 12 faces}}
* Armenian: {{t|hy|տասներկուանիստ}} 
* Azerbaijani: {{t|az|dodekaedr}}
* Catalan: {{t+|ca|dodecàedre}}, {{t+|ca|dodecaedre|m}}
* Chinese:
*: Mandarin: {{t+|cmn|正十二面體|tr=zhèngshí'èr miàntǐ}}
* Czech: {{t+|cs|dvanáctistěn|m}}, {{t+|cs|dodekaedr|m}}
{{trans-bottom}}
"""


# ----------------------------------------------------------------
# parse_item()
# ----------------------------------------------------------------


class TestParseItem:
    def test_minimal(self):
        item = parse_item(template("{{t|hy|տասներկուանիստ}}"))
        assert item == TranslationItem(
            lang_code="hy", term="տասներկուանիստ", template="t"
        )

    def test_plus_template_keeps_name(self):
        assert parse_item(template("{{t+|ca|dodecàedre}}")).template == "t+"

    @pytest.mark.parametrize(
        "name", ["t", "t+", "t-", "t-check", "t+check", "tt", "tt+"]
    )
    def test_template_name_preserved(self, name):
        assert parse_item(template("{{%s|de|Haus}}" % name)).template == name

    def test_single_gender(self):
        assert parse_item(template("{{t+|ca|dodecaedre|m}}")).genders == ["m"]

    def test_multiple_genders(self):
        assert parse_item(template("{{t+|nl|matchfixing|m|n}}")).genders == ["m", "n"]

    def test_no_gender(self):
        assert not parse_item(template("{{t|az|dodekaedr}}")).genders

    @pytest.mark.parametrize(
        "wikitext, expected",
        [
            ("{{t|nb|sporveg||m}}", ["m"]),
            ("{{t|nb|x|}}", []),
            ("{{t|nb|x|m|}}", ["m"]),
            ("{{t|nb|x||tr=y}}", []),
        ],
    )
    def test_genders_ignore_empty_slots(self, wikitext, expected):
        assert parse_item(template(wikitext)).genders == expected

    def test_transliteration(self):
        item = parse_item(template("{{t+|cmn|正十二面體|tr=zhèngshí'èr miàntǐ}}"))
        assert item.tr == "zhèngshí'èr miàntǐ"
        assert not item.extra  # tr must be popped out of extra

    def test_alt(self):
        item = parse_item(template("{{t|sw|patanisha|alt=-patanisha}}"))
        assert item.alt == "-patanisha"
        assert not item.extra

    def test_other_named_params_go_to_extra(self):
        item = parse_item(template("{{t|ru|слово|m|tr=slovo|sc=Cyrl|lit=word}}"))
        assert item.genders == ["m"]
        assert item.tr == "slovo"
        assert item.extra == {"sc": "Cyrl", "lit": "word"}

    def test_named_params_are_not_genders(self):
        assert not parse_item(template("{{t|ru|слово|tr=slovo}}")).genders

    def test_missing_term(self):
        item = parse_item(template("{{t|xx}}"))
        assert item.lang_code == "xx"
        assert item.term == ""

    def test_whitespace_is_stripped(self):
        item = parse_item(template("{{ t | de | Haus | n }}"))
        assert (item.template, item.lang_code, item.term, item.genders) == (
            "t",
            "de",
            "Haus",
            ["n"],
        )


# ----------------------------------------------------------------
# parse_line()
# ----------------------------------------------------------------


class TestParseLine:
    def test_simple_line(self):
        line = parse_line("* Azerbaijani: {{t|az|dodekaedr}}", parent=None)
        assert line.language == "Azerbaijani"
        assert line.level == 1
        assert line.parent is None
        assert [i.term for i in line.items] == ["dodekaedr"]

    def test_raw_is_preserved(self):
        raw = "* Armenian: {{t|hy|x}} "
        assert parse_line(raw, None).raw == raw

    def test_trailing_whitespace_is_harmless(self):
        line = parse_line("* Armenian: {{t|hy|տասներկուանիստ}} \n", None)
        assert len(line.items) == 1

    def test_two_items_in_order(self):
        line = parse_line(
            "* Catalan: {{t+|ca|dodecàedre}}, {{t+|ca|dodecaedre|m}}", None
        )
        assert [i.term for i in line.items] == ["dodecàedre", "dodecaedre"]
        assert [i.genders for i in line.items] == [[], ["m"]]

    def test_language_header_line_has_no_items(self):
        line = parse_line("* Chinese:", None)
        assert line.language == "Chinese"
        assert not line.items

    def test_nested_line_gets_parent(self):
        line = parse_line("*: Mandarin: {{t+|cmn|x|tr=y}}", parent="Chinese")
        assert line.level == 2
        assert line.parent == "Chinese"
        assert line.items[0].tr == "y"

    def test_double_star_is_level_2(self):
        assert parse_line("** Mandarin: {{t|cmn|x}}", "Chinese").level == 2

    def test_top_level_ignores_parent_argument(self):
        assert parse_line("* German: {{t|de|Haus}}", parent="Chinese").parent is None

    @pytest.mark.parametrize(
        "language", ["Old English", "Norwegian Bokmål", "Min Nan", "Serbo-Croatian"]
    )
    def test_multiword_language_names(self, language):
        line = parse_line("* %s: {{t|xx|y}}" % language, None)
        assert line.language == language

    def test_free_text_without_templates(self):
        line = parse_line("* Klingon: (no term)", None)
        assert line.language == "Klingon"
        assert not line.items

    def test_non_translation_templates_are_ignored(self):
        line = parse_line("* German: {{q|formal}} {{t|de|Haus|n}}", None)
        assert [i.term for i in line.items] == ["Haus"]

    def test_template_nested_in_t_is_not_a_separate_item(self):
        line = parse_line("* German: {{t|de|Haus|tr={{foo|bar}}}}", None)
        assert len(line.items) == 1

    @pytest.mark.parametrize("text", ["just some text", "", "   ", "{{t|de|Haus}}"])
    def test_non_translation_lines_return_none(self, text):
        assert parse_line(text, None) is None


# ----------------------------------------------------------
# parse_translations()
# ----------------------------------------------------------


class TestParseTranslations:
    def test_empty_input(self):
        assert not parse_translations("")

    def test_no_boxes(self):
        assert not parse_translations("===Noun===\n# A thing.\n")

    def test_example_box(self):
        boxes = parse_translations(DODECAHEDRON)
        assert len(boxes) == 1
        box = boxes[0]
        assert box.gloss == "a polyhedron with 12 faces"
        assert [l.language for l in box.lines] == [
            "Armenian",
            "Azerbaijani",
            "Catalan",
            "Chinese",
            "Mandarin",
            "Czech",
        ]

    def test_example_box_chinese_mandarin_hierarchy(self):
        lines = {l.language: l for l in parse_translations(DODECAHEDRON)[0].lines}
        assert lines["Chinese"].level == 1
        assert not lines["Chinese"].items
        assert lines["Mandarin"].level == 2
        assert lines["Mandarin"].parent == "Chinese"
        assert lines["Mandarin"].items[0].tr == "zhèngshí'èr miàntǐ"
        # a level-1 line after the nested one must not inherit the parent
        assert lines["Czech"].parent is None

    def test_example_box_items(self):
        lines = {l.language: l for l in parse_translations(DODECAHEDRON)[0].lines}
        assert [i.term for i in lines["Catalan"].items] == ["dodecàedre", "dodecaedre"]
        assert lines["Catalan"].items[1].genders == ["m"]
        assert [i.genders for i in lines["Czech"].items] == [["m"], ["m"]]

    def test_text_outside_box_is_ignored(self):
        text = (
            "* German: {{t|de|ignored}}\n"
            "{{trans-top|x}}\n* French: {{t|fr|maison}}\n{{trans-bottom}}\n"
            "* Spanish: {{t|es|ignored}}\n"
        )
        boxes = parse_translations(text)
        assert len(boxes) == 1
        assert [l.language for l in boxes[0].lines] == ["French"]

    def test_two_boxes(self):
        text = (
            "{{trans-top|first}}\n* French: {{t|fr|a}}\n{{trans-bottom}}\n"
            "{{trans-top|second}}\n* German: {{t|de|b}}\n{{trans-bottom}}\n"
        )
        boxes = parse_translations(text)
        assert [b.gloss for b in boxes] == ["first", "second"]
        assert [b.lines[0].language for b in boxes] == ["French", "German"]

    def test_parent_does_not_leak_between_boxes(self):
        text = (
            "{{trans-top|first}}\n* Chinese:\n{{trans-bottom}}\n"
            "{{trans-top|second}}\n*: Mandarin: {{t|cmn|x}}\n{{trans-bottom}}\n"
        )
        assert parse_translations(text)[1].lines[0].parent is None

    def test_checktrans_top(self):
        text = "{{checktrans-top}}\n* French: {{t|fr|maison}}\n{{trans-bottom}}\n"
        boxes = parse_translations(text)
        assert len(boxes) == 1
        assert boxes[0].lines[0].items[0].term == "maison"

    def test_box_without_gloss(self):
        text = "{{trans-top}}\n* French: {{t|fr|maison}}\n{{trans-bottom}}\n"
        assert parse_translations(text)[0].gloss is None

    def test_unclosed_box_at_end_of_text(self):
        text = "{{trans-top|x}}\n* French: {{t|fr|maison}}\n"
        boxes = parse_translations(text)
        assert len(boxes) == 1
        assert len(boxes[0].lines) == 1

    def test_blank_line_closes_box(self):
        text = "{{trans-top|x}}\n* French: {{t|fr|maison}}\n\n* German: {{t|de|Haus}}\n"
        boxes = parse_translations(text)
        assert len(boxes) == 1
        assert [l.language for l in boxes[0].lines] == ["French"]

    def test_empty_box(self):
        boxes = parse_translations("{{trans-top|x}}\n{{trans-bottom}}\n")
        # An empty box is still a box
        assert boxes == [TranslationBox("x", [])]

    def test_unparseable_line_inside_box_is_skipped(self):
        text = (
            "{{trans-top|x}}\nstray text\n* French: {{t|fr|maison}}\n{{trans-bottom}}\n"
        )
        boxes = parse_translations(text)
        assert [l.language for l in boxes[0].lines] == ["French"]

    def test_crlf_line_endings(self):
        text = DODECAHEDRON.replace("\n", "\r\n")
        boxes = parse_translations(text)
        assert len(boxes[0].lines) == 6

    def test_lines_are_translationline_instances(self):
        line = parse_translations(DODECAHEDRON)[0].lines[0]
        assert isinstance(line, TranslationLine)
        assert line.raw.startswith("* Armenian")

    def test_box_whitespace(self):
        text = (
            "{{ trans-top|first}}\n* French: {{t|fr|a}}\n{{ trans-bottom}}\n"
            "{{trans-top |second}}\n* German: {{t|de|b}}\n{{trans-bottom }}\n"
            "{{ trans-top |third}}\n* Swahili: {{t|sw|b}}\n{{ trans-bottom }}\n"
        )
        boxes = parse_translations(text)
        assert [b.gloss for b in boxes] == ["first", "second", "third"]
        assert [b.lines[0].language for b in boxes] == ["French", "German", "Swahili"]

    def test_box_multitrans(self):
        text = (
            "{{ trans-top|first}}{{multitrans|data=\n* French: {{tt|fr|a}}\n}}{{ trans-bottom}}\n"
            "{{trans-top |second}}\n* German: {{tt|de|b}}\n{{trans-bottom }}\n"
            "{{ trans-top |third}}{{multitrans|data=\n* Swahili: {{tt|sw|b}}\n}}{{ trans-bottom }}\n"
        )
        boxes = parse_translations(text)
        assert [b.gloss for b in boxes] == ["first", "second", "third"]
        assert [b.lines[0].language for b in boxes] == ["French", "German", "Swahili"]

    def test_box_unparsed_lines(self):
        text = "{{trans-top|trans}}\n* French: {{tt|fr|a}}\nfoo\n* bar\n{{ trans-bottom}}\n"
        unparsed_lines = []
        boxes = parse_translations(text, unparsed_lines=unparsed_lines)
        assert [b.gloss for b in boxes] == ["trans"]
        assert [b.lines[0].language for b in boxes] == ["French"]
        assert unparsed_lines == ["foo", "* bar"]

    def test_box_unparsed_lines_multitrans_begin(self):
        text = "{{trans-top|trans}}\n{{multitrans|data=\nfoo\n}}{{ trans-bottom}}\n"
        unparsed_lines = []
        boxes = parse_translations(text, unparsed_lines=unparsed_lines)
        assert [b.gloss for b in boxes] == ["trans"]
        assert [b.lines for b in boxes] == [[]]
        assert unparsed_lines == ["foo"]

    def test_box_unparsed_lines_multitrans_end(self):
        text = "{{trans-top|trans}}{{multitrans|data=\nfoo\n}}\n{{ trans-bottom}}\n"
        unparsed_lines = []
        boxes = parse_translations(text, unparsed_lines=unparsed_lines)
        assert [b.gloss for b in boxes] == ["trans"]
        assert [b.lines for b in boxes] == [[]]
        assert unparsed_lines == ["foo"]
