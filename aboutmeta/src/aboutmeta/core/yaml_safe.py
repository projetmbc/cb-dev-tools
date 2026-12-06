#!/usr/bin/env python3

###
# We expose ''yaml.safe_dump'' as ''yaml_safe_dump''.
###
from yaml import (
    load     as _load,
    load_all as _load_all,
    safe_dump as yaml_safe_dump,
    SafeLoader,
)


# ------------------------------ #
# --     YAML EXTRACTION      -- #
# -- ONLY FINAL STRING VALUES -- #
# ------------------------------ #

class SafeStrLoader(SafeLoader):
    pass

SafeStrLoader.yaml_implicit_resolvers = dict()


###
# prototype::
#     content: YYYY
#
#     :return: XXXX.
###
yaml_str_load = lambda content: _load(
    content,
    Loader = SafeStrLoader
)


###
# prototype::
#     content: YYYY
#
#     :return: XXXX.
###
yaml_str_load_all = lambda content: _load_all(
    content,
    Loader = SafeStrLoader
)


# ----------- #
# -- TESTS -- #
# ----------- #

if __name__ == "__main__":
# dev:
    INTERACTIVE_SESSION = True
    # INTERACTIVE_SESSION = False
# :dev

    from io import StringIO

# dev:
    if INTERACTIVE_SESSION:
        from pprint import pprint

        from yaml import (
            safe_load
        )

        raw_yaml = """
service: extraction
about:
  - date: 2026-10-12
  - active: yes
version:
  semantic:
    minor: 67
        """

        stream = StringIO(raw_yaml)

        print('str extraction')
        pprint(yaml_str_load(stream))

        print('std extraction')
        pprint(safe_load(raw_yaml))
# :dev
