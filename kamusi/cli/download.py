# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Download lemmas and store them in a directory
"""

__license__ = "GPL-3.0-or-later"

from pathlib import Path

import click

from kamusi.download import download_lemmas


@click.command()
@click.option("--lang", type=str, required=True, help="Language code")
@click.option(
    "--out",
    "out_dir",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="Directory for output",
)
def main(lang, out_dir):
    """
    Download lemmas and store them in a directory
    """
    download_lemmas(lang, out_dir)


if __name__ == "__main__":
    main()  # pylint: disable=no-value-for-parameter
