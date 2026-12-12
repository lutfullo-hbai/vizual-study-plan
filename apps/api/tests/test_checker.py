import pytest

from app.application.checker import (
    PyodideChecker,
    PyodideTest,
    TerminalChecker,
    build_pyodide_snippet,
    evaluate_results,
    parse_checker,
    parse_pyodide_output,
    parse_pyodide_tests,
)


def test_parse_pyodide_tests_validates_shape() -> None:
    tests = parse_pyodide_tests([{"name": "a", "code": "assert True"}])

    assert tests == (PyodideTest(name="a", code="assert True"),)
    with pytest.raises(ValueError, match="non-empty"):
        parse_pyodide_tests([{"name": "", "code": "assert True"}])
    with pytest.raises(ValueError, match="duplicate"):
        parse_pyodide_tests(
            [
                {"name": "a", "code": "assert True"},
                {"name": "a", "code": "assert True"},
            ]
        )


def test_parse_checker_variants() -> None:
    pyodide = parse_checker({"tests": [{"name": "a", "code": "assert True"}]})
    terminal = parse_checker({"expected_commands": ["git init"]})
    from_list = parse_checker([{"name": "a", "code": "assert True"}])
    empty = parse_checker({})

    assert isinstance(pyodide, PyodideChecker)
    assert isinstance(terminal, TerminalChecker)
    assert terminal.expected_commands == ("git init",)
    assert isinstance(from_list, PyodideChecker)
    assert empty == PyodideChecker(tests=())


def test_build_pyodide_snippet_format() -> None:
    snippet = build_pyodide_snippet(
        "yosh = 12",
        (PyodideTest(name="yosh 12 ga teng", code="assert yosh == 12"),),
    )

    assert snippet.startswith("yosh = 12")
    assert 'exec("assert yosh == 12")' in snippet
    assert "print('PASS::' + \"yosh 12 ga teng\")" in snippet
    assert "print('FAIL::' + \"yosh 12 ga teng\")" in snippet


def test_parse_pyodide_output_defaults_missing_to_failed() -> None:
    tests = (PyodideTest("a", "assert True"), PyodideTest("b", "assert True"))

    assert parse_pyodide_output("x\nPASS::a\n", tests) == {"a": True, "b": False}
    assert parse_pyodide_output("FAIL::a\nPASS::b\n", tests) == {"a": False, "b": True}


def test_evaluate_results_requires_all_named_tests() -> None:
    assert evaluate_results(["a", "b"], {"a": True, "b": True}) is True
    assert evaluate_results(["a", "b"], {"a": True}) is False
    assert evaluate_results([], {"a": True}) is False
