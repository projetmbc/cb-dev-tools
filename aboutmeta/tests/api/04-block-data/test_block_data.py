#!/usr/bin/env python3

# Needed extra imports.

from aboutmeta.core.temp_dirtree import temp_dirtree

from aboutmeta.amdata import *

import pytest

import re

from yaml import (
    safe_dump,
    load_all as yaml_load_all,
    SafeLoader,
)

from benedict import benedict


# -------------------- #
# -- VERY SAFE YAML -- #
# -------------------- #

class SafeStrLoader(SafeLoader):
    pass

KEEP_TAGS = {
    "tag:yaml.org,2002:null",
    "tag:yaml.org,2002:bool",
}

for first_char, resolvers in list(SafeStrLoader.yaml_implicit_resolvers.items()):
    SafeStrLoader.yaml_implicit_resolvers[first_char] = [
        (tag, regexp)
        for tag, regexp in resolvers
        if tag in KEEP_TAGS
    ]


# --------------- #
# -- CONSTANTS -- #
# --------------- #

THIS_DIR          = Path(__file__).parent
CONTRIB_TESTS_DIR = THIS_DIR / 'contribs'


PATTERN_YAML_ELT = re.compile(r'^_elt-(?P<nat>\d+)$')


for n in [
    'attr',
    'str',
    'list',
]:
    globals()[
        f"TAG_{n.upper()}_TESTED"
    ] = f'_{n}'


# ----------- #
# -- TOOLS -- #
# ----------- #

def validate_one_val(
    pydata  : object,
    specs   : dict,
    data_ref: str
):
    for what, subspecs in specs.items():
# YAML list element.
        match = PATTERN_YAML_ELT.match(what)

        if match:
            i = int(match.group('nat')) - 1

            validate_one_val(
                pydata   = pydata[i],
                specs    = subspecs,
                data_ref = data_ref
            )

            continue

# Testing string value.
        if what == TAG_STR_TESTED:
            assert str(pydata) == subspecs, \
                   f'{data_ref} [{what}]'

            continue

# Testing list value.
        if what == TAG_LIST_TESTED:
            for pdt, spcs in zip(
                pydata,
                specs[TAG_LIST_TESTED]
            ):
                validate_one_val(
                    pydata   = pdt,
                    specs    = spcs,
                    data_ref = data_ref
                )

            continue

# Accessing attributes.
        if what == TAG_ATTR_TESTED:
            for attrname in subspecs:
                validate_one_val(
                    pydata   = getattr(pydata, attrname),
                    specs    = subspecs[attrname],
                    data_ref = data_ref
                )

            continue

# Something wrong.
        raise KeyError(
            f'[validate_one_val] {what = !r} not implemented'
        )


def validate_keypath(
    keypath : list[str],
    pydata  : object,
    tests   : dict,
    data_ref: str
):
# We have not a dict.
    if not isinstance(pydata, benedict):
        validate_one_val(
            pydata   = pydata,
            specs    = tests,
            data_ref = data_ref
        )

# We have not a sub dict.
    elif not isinstance(pydata[keypath], benedict):
        validate_one_val(
            pydata   = pydata[keypath],
            specs    = tests[keypath],
            data_ref = data_ref
        )

# We have a dict.
    else:
        for k, v in pydata[keypath].items():
            if k[0] == '_':
                validate_one_val(
                    pydata   = pydata[keypath],
                    specs    = tests[keypath],
                    data_ref = data_ref
                )


            else:
                keypath.append(k)

                validate_keypath(
                    keypath  = keypath,
                    pydata   = pydata,
                    tests    = tests,
                    data_ref = data_ref
                )

                keypath.pop(-1)


def validate(
    flavour : str,
    data    : list | dict,
    tests   : dict,
    data_ref: str,
):
# We will work with keypaths.
    tests = benedict(tests)

# Let's parse the data.
    with temp_dirtree('- about.yaml') as tmpdir:
        with open(
            f'{tmpdir}/about.yaml',
            mode     = 'w',
            encoding = 'utf-8'
        ) as f:
            safe_dump(
                data          = {flavour: data},
                stream        = f,
                allow_unicode = True,
                sort_keys     = False,
            )

            amdata = AMData(
                flavour = [flavour],
                parent  = tmpdir,
            )

            amdata.build()

            data_parsed = amdata.data[flavour]

# Check values after parsing.
    for key in tests:
# Keypath.
        if key[0] != '_':
            validate_keypath(
                keypath  = [key],
                pydata   = data_parsed,
                tests    = tests,
                data_ref = data_ref
            )

# No keypath.
        else:
            validate_one_val(
                pydata   = data_parsed,
                specs    = tests,
                data_ref = data_ref
            )


# ------------------ #
# -- GOOD PARSING -- #
# ------------------ #

LIST_TYPE = 'list'
DICT_TYPE = 'dict'

def test_yaml_data_parsing() -> None:
    for tdir in sorted(CONTRIB_TESTS_DIR.glob('*')):
        if not tdir.is_dir():
            continue

        for tfile in sorted(tdir.glob('*.yaml')):
            data_ref = (
                f'{tfile.parent.name}/{tfile.name}'
            )
# Let's normalize the data tested.
            mandatory, data, tests = list(
                yaml_load_all(
                    tfile.read_text(),
                    Loader = SafeStrLoader
                )
            )

            if type(data) == list:
                data_type = LIST_TYPE

            elif type(data) == dict:
                data_type = DICT_TYPE

            else:
                TYPE_BUG

            if not mandatory is None:
                if data_type == LIST_TYPE:
                    data = mandatory + data

                elif data_type == DICT_TYPE:
                    data = mandatory | data

            if data_type == DICT_TYPE:
                data = benedict(data)

# Let's do the tests.
            validate(
                flavour  = tdir.name,
                data     = data,
                tests    = tests,
                data_ref = data_ref
            )
