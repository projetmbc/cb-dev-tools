#!/usr/bin/env python3

from typing import (
    Iterator,
    Callable,
)


###
# We expose ''yaml.safe_dump'' as ''yaml_safe_dump'' for consistent
# API naming.
###
from yaml import (
    safe_dump  as yaml_safe_dump,
    load       as __load,
    load_all   as __load_all,
    SafeLoader as __SafeLoader,
)


# ------------------------------ #
# --     YAML EXTRACTION      -- #
# -- ONLY FINAL STRING VALUES -- #
# ------------------------------ #

class YAMLSafeStrLoader(__SafeLoader):
    ...

YAMLSafeStrLoader.yaml_implicit_resolvers = dict()


###
# prototype::
#     content: a \yaml data (a single \docu).
#
#     :return: \python representation of the \yaml data containing
#         only final string values (excluding booleans, None, or
#         other non-string types).
###
yaml_str_load: Callable[
    [str],
    object
] = lambda content: __load(
    content,
    Loader = YAMLSafeStrLoader
)


###
# prototype::
#     content: \yaml docs.
#
#     :yield: same kind of \python \obj as ''yaml_str_load'', one
#         per docu.
#
#     :see: yaml_str_load
###
yaml_str_load_all: Callable[
    [str],
    Iterator[object]
] = lambda content: __load_all(
    content,
    Loader = YAMLSafeStrLoader
)


# ----------- #
# -- TESTS -- #
# ----------- #

if __name__ == "__main__":
# dev:
    INTERACTIVE_SESSION = True
    INTERACTIVE_SESSION = False
# :dev

    RAW_DATA_YAML = """
service: extraction
# ---
about:
  - date: 2026-10-12
  - active: yes
  - status : null
# ---
version:
  semantic:
    minor: 67
    """

    RAW_DOCS_YAML = RAW_DATA_YAML.replace('# ', '')

# dev:
    if INTERACTIVE_SESSION:
        from pprint import pprint

        from yaml import (
            safe_load,
            safe_load_all,
        )

        print()
        print('DATA - STR extraction')
        pprint(yaml_str_load(RAW_DATA_YAML))

        print()
        print('DATA - STD extraction')
        pprint(safe_load(RAW_DATA_YAML))

        print()
        print('DOCS - STR extraction')
        pprint(
            list(
                yaml_str_load_all(RAW_DOCS_YAML)
            )
        )

        print()
        print('DOCS - STD extraction')
        pprint(
            list(
                safe_load_all(RAW_DOCS_YAML)
            )
        )
# :dev

# -- Recu. check of types -- #
    def _recu_only_str(
        data   : object,
        keypath: list[str],
    ) -> None:
        if isinstance(data, dict):
            for k, v in data.items():
                keypath.append(k)
                _recu_only_str(v, keypath)
                keypath.pop(-1)

        elif isinstance(data, list):
            for i, v in enumerate(data, start = 1):
                last_key = keypath[-1]
                keypath[-1] += f'[{i}]'
                _recu_only_str(v, keypath)
                keypath[-1] = last_key

        else:
            assert type(data) == str, \
                   f'Not a string. See keypath: {".".join(keypath)}'

# -- Checking data -- #
    def test_yaml_safe_single_data_str() -> None:
        data = yaml_str_load(RAW_DATA_YAML)

        _recu_only_str(data, [])

    test_yaml_safe_single_data_str()

# -- Checking docs -- #
    def test_yaml_safe_docs_data_str() -> None:
        data = yaml_str_load_all(RAW_DOCS_YAML)

        for i, d in enumerate(data, start = 1):
            _recu_only_str(d, [f'<DOC-{i}>'])

    test_yaml_safe_docs_data_str()
