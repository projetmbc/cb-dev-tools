**Example 1.** This first example demonstrates how to handle mandatory data so that you do not have to specify it in every test file. This is done via the special `__mandatory__.yaml` file. Here, only the `desc` field is mandatory, and we can assign it the dummy value `...`.

<!-- BLOCK TESTS - PROJECT - MANDATORY - START -->

~~~yaml
# 'tests/data/project/__mandatory__.yaml' file (2026-11-29).

desc: ...
~~~

<!-- BLOCK TESTS - PROJECT - MANDATORY - END -->
