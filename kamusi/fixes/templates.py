# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Various cleanups
"""

__license__ = "GPL-3.0-or-later"

import re

import mwparserfromhell

_NUMBERED_PARAM = re.compile(r"^(.+?)(\d+)$")


# Templates that don't support inline parameter syntax.
SKIP_TEMPLATES = {
    # No support for inline syntax
    "&lit",
    # Numbers have different meanings
    "sw-der",
    "sw-decl",
    "sw-decl-verbal",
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

            # foo1 -> positional[1]
            # foo2 -> positional[2]
            if number >= len(positional):
                continue

            # gloss -> t
            if prefix == "gloss":
                prefix = "t"

            additions.setdefault(number, []).append(f"<{prefix}:{value}>")
            remove.append(param)

        for index, inline in additions.items():
            positional[index].value = str(positional[index].value).rstrip() + "".join(
                inline
            )

        for param in remove:
            template.remove(param)

    return str(code)


def convert_prefix_to_affix(text):
    """
    Convert "prefix" templates to "affix", which requires adding the
    hyphen explicitly to the first term (the prefix).
    """
    wikicode = mwparserfromhell.parse(text)

    for template in wikicode.filter_templates():
        if template.name.matches(("pre", "prefix")):
            # Change the template name
            template.name = "affix"

            # Get positional parameters (non-named)
            positional = [param for param in template.params if not param.showkey]

            # First positional param is the language code
            # Second positional param is the first term - add hyphen if not already present
            if len(positional) >= 2:
                term = str(positional[1].value).strip()
                if not term.endswith("-"):
                    positional[1].value = term + "-"

            if template.has("alt1"):
                alt = template.get("alt1")
                alt_text = str(alt.value).strip()
                # Skip empty values so we don't create a lone "-"
                if alt_text and not alt_text.endswith("-"):
                    alt.value = alt_text + "-"

    return str(wikicode)
