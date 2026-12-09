"""The hinted scripts stay hinted: every function says what it takes and returns."""

import inspect
import sys
import typing
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import appconfig  # noqa: E402
import bootstrap_ia  # noqa: E402
import build_ia  # noqa: E402
import fetch_annotations  # noqa: E402

# Add a script here once all its functions are hinted.
HINTED = [appconfig, bootstrap_ia, build_ia, fetch_annotations]


@pytest.mark.parametrize("module", HINTED, ids=lambda m: m.__name__)
def test_every_function_annotates_each_parameter_and_its_return(module):
    # get_type_hints evaluates the annotations, so one that does not resolve
    # on this interpreter (3.9 is the floor, and CI runs it) raises here
    functions = [
        fn
        for _, fn in inspect.getmembers(module, inspect.isfunction)
        if fn.__module__ == module.__name__
    ]
    assert functions
    missing = {}
    for fn in functions:
        hints = typing.get_type_hints(fn)
        unhinted = {*inspect.signature(fn).parameters, "return"} - set(hints)
        if unhinted:
            missing[fn.__name__] = sorted(unhinted)
    assert missing == {}
