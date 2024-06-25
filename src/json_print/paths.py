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


def json_path_in_paths(path1: List[str], paths: List[List[str]]) -> bool:
    return any(json_path_in_path(path1, path2) for path2 in paths)


def json_path_in_path(path1: List[str], path2: List[str]) -> bool:
    if len(path2) > len(path1):
        return False

    for p1, p2 in zip(path1, path2):
        if p2 == "*":
            continue
        if p1 != p2:
            return False

    return True


def json_path_in_path_remains(path1: List[str], path2: List[str]) -> Tuple[bool, List[str]]:
    """ """
    if len(path2) > len(path1):
        return True, path2[len(path1) :]

    for p1, p2 in zip(path1, path2):
        if p2 == "*":
            continue
        if p1 != p2:
            return False, []

    return True, path2[len(path1) :]


def matched_sub_paths(path: List[str], paths: List[List[str]]) -> List[List[str]]:
    result = []

    for p in paths:
        is_match, remaining = json_path_in_path_remains(path, p)

        if is_match:
            result.append(remaining)

    return result
