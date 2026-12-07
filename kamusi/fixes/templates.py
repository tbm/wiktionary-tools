# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Various cleanups
"""

__license__ = "GPL-3.0-or-later"

import re

import mwparserfromhell

from kamusi.templates import term_offset

_NUMBERED_PARAM = re.compile(r"^(.+?)(\d+)$")

# Templates that don't support inline parameter syntax.
SKIP_TEMPLATES = {
    # No support for inline syntax
    "&lit",
    # Numbers have different meanings
    "sw-der",
    "sw-decl",
    "sw-decl-verbal",
    "head",
}

# Templates that support unnumbered parameters as equivalent to
# parameter 1.
UNNUMBERED_AS_ONE = {
    "reduplication",
    "rdp",
    "redup",
    "coordinate terms",
    "coo",
    "coord",
    "cot",
    "antonyms",
    "antonym",
    "ant",
    "synonyms",
    "syn",
}


def convert_inline_params(text):
    """
    Convert templates to inline parameters, e.g.
    {{<af|sw|foo|alt1=-foo>}} to {{af|sw|foo<alt:-foo>}}"
    """
    code = mwparserfromhell.parse(text)

    for template in code.filter_templates(recursive=True):
        if template.name.matches(SKIP_TEMPLATES):
            continue

        positional = [param for param in template.params if not param.showkey]

        if len(positional) < 2:
            continue

        additions = {}
        remove = []

        for param in template.params:
            if not param.showkey:
                continue

            name = str(param.name).strip()
            value = str(param.value).strip()

            match = _NUMBERED_PARAM.fullmatch(name)

            if match:
                prefix, number = match.groups()
                number = int(number)
            elif template.name.matches(UNNUMBERED_AS_ONE):
                prefix = name
                number = 1
            else:
                # Unnumbered parameter on a template that doesn't
                # support this conversion.
                continue

            index = number + term_offset(template.name.strip()) - 1
            if index >= len(positional):
                continue

            # gloss -> t
            if prefix == "gloss":
                prefix = "t"

            additions.setdefault(index, []).append(f"<{prefix}:{value}>")
            remove.append(param)

        for index, inline in additions.items():
            positional[index].value = str(positional[index].value).rstrip() + "".join(
                inline
            )

        for param in remove:
            template.remove(param)

    return str(code)


def _add_hyphen(param):
    """
    Append a hyphen to a param's value, preserving surrounding whitespace.

    Does nothing if the value is empty or already ends in a hyphen.
    """
    raw = str(param.value)
    text = raw.strip()
    if text and not text.endswith("-"):
        # Insert the hyphen right after the stripped text
        param.value = raw.replace(text, text + "-", 1)


def _rename_template(template, new_name):
    """
    Rename a template, preserving whitespace around its name.
    """
    raw = str(template.name)
    old = raw.strip()
    template.name = raw.replace(old, new_name, 1)


PREFIX_RENAMES = {"pre": "af", "prefix": "affix"}
# Params that display the first term, so they need the hyphen too
FIRST_TERM_DISPLAY_PARAMS = ("alt1", "tr1")


def convert_prefix_to_affix(text):
    """
    Convert "prefix" templates to "affix", which requires adding the
    hyphen explicitly to the first term (the prefix).
    """
    wikicode = mwparserfromhell.parse(text)

    for template in wikicode.filter_templates():
        old_template_name = str(template.name).strip()
        if old_template_name not in PREFIX_RENAMES:
            continue

        _rename_template(template, PREFIX_RENAMES[old_template_name])

        if template.has(2):
            _add_hyphen(template.get(2))

        for param_name in FIRST_TERM_DISPLAY_PARAMS:
            if template.has(param_name):
                _add_hyphen(template.get(param_name))

    return str(wikicode)
