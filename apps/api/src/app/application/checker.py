"""Checker specifications and Pyodide snippet building (stage-1 contract).

Execution itself stays in the browser (Pyodide) until the server sandbox
(M6-09); this module owns the shared definition parsing, snippet format,
and outcome aggregation so both sides agree on the wire protocol.
"""

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class PyodideTest:
    name: str
    code: str


@dataclass(frozen=True)
class PyodideChecker:
    tests: tuple[PyodideTest, ...] = ()


@dataclass(frozen=True)
class TerminalChecker:
    expected_commands: tuple[str, ...] = ()


CheckerSpec = PyodideChecker | TerminalChecker


def parse_pyodide_tests(raw: object) -> tuple[PyodideTest, ...]:
    if not isinstance(raw, list):
        raise ValueError("tests must be a list")
    tests: list[PyodideTest] = []
    seen: set[str] = set()
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("each test must be an object")
        name = item.get("name")
        code = item.get("code")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("test name must be a non-empty string")
        if not isinstance(code, str) or not code.strip():
            raise ValueError("test code must be a non-empty string")
        if name in seen:
            raise ValueError(f"duplicate test name: {name}")
        seen.add(name)
        tests.append(PyodideTest(name=name, code=code))
    return tuple(tests)


def parse_terminal_commands(raw: object) -> tuple[str, ...]:
    if not isinstance(raw, list):
        raise ValueError("expected_commands must be a list")
    commands: list[str] = []
    for item in raw:
        if not isinstance(item, str) or not item.strip():
            raise ValueError("each expected command must be a non-empty string")
        commands.append(item)
    return tuple(commands)


def parse_checker(raw: object) -> CheckerSpec:
    """Parses a stored checker payload (lab step checker / practice tests)."""
    if isinstance(raw, list):
        return PyodideChecker(tests=parse_pyodide_tests(raw))
    if not isinstance(raw, dict):
        raise ValueError("checker must be an object")
    if isinstance(raw.get("tests"), list):
        return PyodideChecker(tests=parse_pyodide_tests(raw["tests"]))
    if isinstance(raw.get("expected_commands"), list):
        return TerminalChecker(expected_commands=parse_terminal_commands(raw["expected_commands"]))
    return PyodideChecker(tests=())


def build_pyodide_snippet(code: str, tests: tuple[PyodideTest, ...]) -> str:
    """Mirrors the browser harness in web/src/lib/pyodide/checker.ts."""
    blocks: list[str] = []
    for test in tests:
        blocks.append(
            "\n".join(
                [
                    "try:",
                    f"    exec({json.dumps(test.code)})",
                    f"    print('PASS::' + {json.dumps(test.name)})",
                    "except Exception:",
                    f"    print('FAIL::' + {json.dumps(test.name)})",
                ]
            )
        )
    return "\n\n".join([code, *blocks])


def parse_pyodide_output(stdout: str, tests: tuple[PyodideTest, ...]) -> dict[str, bool]:
    results = {test.name: False for test in tests}
    for line in stdout.splitlines():
        if line.startswith("PASS::"):
            name = line.removeprefix("PASS::")
            if name in results:
                results[name] = True
        elif line.startswith("FAIL::"):
            name = line.removeprefix("FAIL::")
            if name in results:
                results[name] = False
    return results


def evaluate_results(valid_names: list[str] | tuple[str, ...], results: dict[str, bool]) -> bool:
    """All named tests must be present and passing."""
    return len(valid_names) > 0 and all(results.get(name, False) for name in valid_names)
