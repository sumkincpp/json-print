# Pytest parameterized tests

import pytest
from json_print.paths import find_sub_paths, json_path_to_list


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
def test_find_sub_paths(path, paths, expected):
    assert find_sub_paths(path, paths) == expected
