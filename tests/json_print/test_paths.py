# Pytest parameterized tests

import pytest
from json_print.paths import json_path_in_path, json_path_to_list, matched_sub_paths


@pytest.mark.parametrize(
    "input_path, expected_output",
    [
        ("roas[*].sub[0]", ["roas", "*", "sub", "0"]),
        ("roas[10].sub[0]", ["roas", "10", "sub", "0"]),
        ("roas[0].sub[0]", ["roas", "0", "sub", "0"]),
        ("path.to[1].item", ["path", "to", "1", "item"]),
        ("simple.path", ["simple", "path"]),
        ("array[0]", ["array", "0"]),
        ("nested.path[2].sub[3].item", ["nested", "path", "2", "sub", "3", "item"]),
    ],
)
def test_json_path_to_list_valid(input_path, expected_output):
    assert json_path_to_list(input_path) == expected_output


@pytest.mark.parametrize(
    "path1,path2,expected",
    [
        (["roas", "10", "sub", "0"], ["roas", "10", "sub", "0"], True),
        (["roas", "10", "sub", "0"], ["roas", "10"], True),
        (["roas", "10", "sub", "0"], ["roas", "*"], True),
        (["roas", "10", "sub", "0"], ["*"], True),
        ([], [], True),
        (["roas"], [], True),
        (["roas", "10", "sub", "0"], ["x"], False),
        (["roas", "10", "sub", "0"], ["roas", "11"], False),
    ],
)
def test_json_path_in(path1, path2, expected):
    assert json_path_in_path(path1, path2) == expected


@pytest.mark.parametrize(
    "input_path, expected_error",
    [
        ("invalid[[0]]", "Nested brackets are not allowed"),
        ("invalid[0]]", "Closing bracket without opening bracket"),
        ("invalid[0", "Unclosed bracket"),
    ],
)
def test_json_path_to_list_invalid(input_path, expected_error):
    with pytest.raises(ValueError, match=expected_error):
        json_path_to_list(input_path)


@pytest.mark.parametrize(
    "path,paths,expected",
    [
        (
            ["metadata"],
            [["roas", "*"], ["metadata", "talfiles"], ["*", "x"]],
            [["talfiles"], ["x"]],
        )
    ],
)
def test_matched_sub_paths(path, paths, expected):
    assert matched_sub_paths(path, paths) == expected
