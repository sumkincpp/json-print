import dataclasses
import io
import json
import os
import shlex
import subprocess
from tempfile import NamedTemporaryFile
from typing import List
from unittest import mock

import pytest
from _pytest.mark.structures import ParameterSet
from json_print.print import format_json_with_paths
from ruamel.yaml import YAML

SCRIPT_PATH = os.path.dirname(os.path.realpath(__file__))
FIXTURES_PATH = os.path.join(SCRIPT_PATH, "fixtures")

KEEP_TMP_FILES = os.environ.get("KEEP_TMP_FILES", "false").lower() in ["true", "1"]

TEST_GENERATE_FIXTURES = os.environ.get("TEST_GENERATE_FIXTURES", "false").lower() in ["true", "1"]

yaml = YAML()


@dataclasses.dataclass
class JPTestCase:
    input_file: str
    expected_output_file: str
    rules_file: str
    _rules_data: dict = dataclasses.field(init=False)

    @staticmethod
    def from_name(test_name: str) -> "JPTestCase":
        input_file = os.path.join(FIXTURES_PATH, f"{test_name}_input.json")
        expected_output_file = os.path.join(FIXTURES_PATH, f"{test_name}_output.json")
        rules_file = os.path.join(FIXTURES_PATH, f"{test_name}_rules.yaml")

        return JPTestCase(input_file, expected_output_file, rules_file)

    def __post_init__(self):
        with open(self.rules_file) as f:
            self._rules_data = yaml.load(f)

    @property
    def paths(self):
        return self._rules_data["paths"]

    @property
    def indent(self):
        return self._rules_data["indent"]

    @property
    def input_file_data(self):
        with open(self.input_file) as f:
            return json.load(f)


def discover_tests() -> List[ParameterSet]:
    # list fixtures, find input files
    # return list of test names

    result = []

    for _, _, files in os.walk(FIXTURES_PATH):
        for file in files:
            if file.endswith("_input.json"):
                test_name = file.replace("_input.json", "")

                discovered_test = pytest.param(test_name, id=test_name)

                result.append(discovered_test)

    return result


@pytest.mark.parametrize("test_name", discover_tests())
def test_format_json_with_paths(test_name: str):
    jp_test_case = JPTestCase.from_name(test_name)

    result_str = format_json_with_paths(
        jp_test_case.input_file_data,
        jp_test_case.paths,
        jp_test_case.indent,
    )

    tmpfile = NamedTemporaryFile(delete=KEEP_TMP_FILES)

    with open(tmpfile.name, "w") as f:
        f.write(result_str)

    assert_files_equal(tmpfile.name, jp_test_case.expected_output_file)


@pytest.mark.parametrize(
    "data,paths,expected",
    [
        pytest.param({"a": 1, "b": 2, "c": 3}, ["."], '{"a":1,"b":2,"c":3}'),
        pytest.param({"a": 1, "b": [2, 3], "c": 3}, [".b"], '{\n  "a": 1,\n  "b": [2,3],\n  "c": 3\n}'),
        pytest.param({"a": [1, 1], "b": [2, 2], "c": 3}, [".b"], '{\n  "a": [\n    1,\n    1\n  ],\n  "b": [2,2],\n  "c": 3\n}'),
    ],
)
def test_format_json_with_paths_simple(data, paths, expected):
    result = format_json_with_paths(data, paths, 2)

    assert result == expected


def assert_files_equal(file: str, expected_file: str) -> None:
    """Compares file contents using diff command"""
    if TEST_GENERATE_FIXTURES:
        with open(expected_file, "w") as f:
            f.write(open(file).read())

    result = subprocess.run(["diff", file, expected_file], capture_output=True)

    assert result.returncode == 0, "Files are different: " + result.stdout.decode()


def test_main():
    jp_test_case = JPTestCase.from_name("01")
    cli_paths = " ".join([f"--paths={path}" for path in jp_test_case.paths])
    cli_params = cli_paths + " " + jp_test_case.input_file
    f = io.StringIO()

    argv = shlex.split(cli_params)

    print("Running with argv:", argv)

    captured_output = io.StringIO()
    with mock.patch("sys.stdout", captured_output):
        from json_print.print import main

        main(argv)

    tmpfile = NamedTemporaryFile(delete=KEEP_TMP_FILES)

    with open(tmpfile.name, "w") as f:
        # do not print end of file
        f.write(captured_output.getvalue().strip())

    assert_files_equal(tmpfile.name, jp_test_case.expected_output_file)
