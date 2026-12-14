import pytest
from hypothesis import given
from strategies import alt_trees, regexes, words

from regexlib.ast import Regex
from regexlib.naive import naive
from regexlib.nfa import accepts, build
from regexlib.parser import parse


@pytest.mark.parametrize(
    "pattern, accepted, rejected",
    [
        ("", [""], ["a", "aa"]),
        ("()", [""], ["a"]),
        ("a", ["a"], ["", "b", "aa"]),
        (".", ["a", ".", "\n"], ["", "ab"]),
        ("\\.", ["."], ["", "a", ".."]),
        ("a|b", ["a", "b"], ["", "ab", "c"]),
        ("a|()", ["", "a"], ["b", "aa"]),
        ("a|.", ["a", "b", "."], ["", "ab"]),
        ("a|b|c", ["a", "b", "c"], ["", "d", "ab"]),
        ("a|a", ["a"], ["", "aa"]),
    ],
)
def test_build_examples(pattern: str, accepted: list[str], rejected: list[str]) -> None:
    n = build(parse(pattern))
    for w in accepted:
        assert accepts(n, w), w
    for w in rejected:
        assert not accepts(n, w), w


@given(alt_trees)
def test_alt_states_are_numbered(r: Regex) -> None:
    n = build(r)
    assert n.states == frozenset(range(len(n.states)))


@given(alt_trees, words)
def test_alt_agrees_with_naive(r: Regex, w: str) -> None:
    assert accepts(build(r), w) == naive(r, w)


# Until build handles every kind of node, these properties raise
# NotImplementedError, which the mark expects. Remove the marks then.
@pytest.mark.xfail(raises=NotImplementedError, reason="build is not finished")
@given(regexes)
def test_states_are_numbered(r: Regex) -> None:
    n = build(r)
    assert n.states == frozenset(range(len(n.states)))


@pytest.mark.xfail(raises=NotImplementedError, reason="build is not finished")
@given(regexes, words)
def test_build_agrees_with_naive(r: Regex, w: str) -> None:
    assert accepts(build(r), w) == naive(r, w)
