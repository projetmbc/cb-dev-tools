#!/usr/bin/env python3

# Needed extra imports.

from aboutmeta.core.errors import *
from aboutmeta.amdata      import *

import pytest


# --------------- #
# -- CONSTANTS -- #
# --------------- #

THIS_DIR          = Path(__file__).parent
CONTRIB_TESTS_DIR = THIS_DIR / 'contribs'


# ------------------ #
# -- GOOD PARSING -- #
# ------------------ #

def test_yaml_data_parsing() -> None:
    for tdir in sorted(CONTRIB_TESTS_DIR.glob('*')):
        if not tdir.is_dir():
            continue

        print(tdir.name)

        for tfile in sorted(tdir.glob('*.yaml')):
            print(tfile.name)





test_yaml_data_parsing()




# exit()


# --------------------- #
# -- GOOD STRUCTURES -- #
# --------------------- #

def test_yaml_structure_OK() -> None:
    for bname in ALL_BLOCKS:
        contrib_tests = CONTRIB_TESTS_DIR / bname / TAG_OK

        for one_about in contrib_tests.glob(GLOB_ABOUT_SEARCH):
            amdata = AMData.new_instance(
                flavour = [bname],
                parent  = one_about.parent,
            )

            amdata.build(no_parsing = True)


# -------------------- #
# -- BAD STRUCTURES -- #
# -------------------- #

def test_yaml_structure_KO() -> None:
    for bname in ALL_BLOCKS:
        contrib_tests = CONTRIB_TESTS_DIR / bname / TAG_KO

        for one_about in contrib_tests.glob(GLOB_ABOUT_SEARCH):
            amdata = AMData.new_instance(
                flavour = [bname],
                parent  = one_about.parent,
            )

            with pytest.raises((
                KeyPathError,
                ValueError
            )):
                amdata.build(no_parsing = True)
