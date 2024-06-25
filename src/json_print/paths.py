import logging
from typing import Any, List, Tuple

logger = logging.getLogger(__name__)


def json_path_to_list(path: str) -> List[str]:
    """
    Convert a JSON path to a list of parts.

    Args:
        path (str): The JSON path to convert.

    Returns:
        List[str]: The list of parts of the JSON path.

    Examples:
        Example 1:
            path = "roas[*].sub[0]"
            result = ["roas", "*", "sub", "0"]

        Example 2:
            path = "path.to[1].item"
            result = ["path", "to", "1", "item"]

    Raises:
        ValueError: If the path is invalid.
    """
    parts: List[Any] = []
    current_part = ""
    bracket_open = False

    for char in path:
        if char == ".":
            if current_part:
                parts.append(current_part)
                current_part = ""
        elif char == "[":
            if bracket_open:
                raise ValueError("Nested brackets are not allowed")
            if current_part:
                parts.append(current_part)
                current_part = ""
            bracket_open = True
        elif char == "]":
            if not bracket_open:
                raise ValueError("Closing bracket without opening bracket")

            parts.append(current_part)
            current_part = ""
            bracket_open = False
        else:
            current_part += char

    if current_part:
        parts.append(current_part)

    if bracket_open:
        raise ValueError("Unclosed bracket")

    return parts


def is_path_prefix(path: List[str], re_path: List[str]) -> Tuple[bool, List[str]]:
    """
    Check if path1 is a prefix of re_path.

    Args:
        path1 (List[str]): The path to match.
        re_path (List[str]): The path to match against.

    Returns:
        Tuple[bool, List[str]]: A tuple with a boolean indicating if the path matches and the remaining part of re_path.
    """
    for p1, p2 in zip(path, re_path):
        if p1 == p2 or p2 == "*":
            continue

        return False, []

    return True, re_path[len(path) :]


def find_sub_paths(path: List[str], re_paths: List[List[str]]) -> List[List[str]]:
    """
    Find all paths in re_paths that match path and return their remaining parts.

    This function takes a path and matches it against all paths in re_paths.
    For each matching path in re_paths, the function returns the remaining part of that path.

    Args:
        path (List[str]): The path to match.
        re_paths (List[List[str]]): The list of paths to match against.

    Returns:
        List[List[str]]: The list of matched subpaths (remaining parts of matching paths).

    Examples:
        Example 1:
            path = ["metadata"]
            re_paths = [["roas", "*"], ["metadata", "talfiles"], ["*", "x"]]
            result = [["talfiles"], ["x"]]

        Example 2:
            path = ["metadata", "talfiles"]
            re_paths = [["metadata", "talfiles"], ["metadata", "x"]]
            result = [[]]

    Notes:
        - The "*" in re_paths acts as a wildcard, matching any single path component.
        - If a path in re_paths exactly matches the input path, an empty list is returned for that match.
    """
    result = []

    for p in re_paths:
        is_match, remaining = is_path_prefix(path, p)

        if is_match:
            result.append(remaining)

    return result
