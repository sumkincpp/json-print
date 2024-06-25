import argparse
import json
import logging
from typing import Any, Dict, List, Optional

from .paths import json_path_to_list, path_in_paths

logger = logging.getLogger(__name__)


def print_json_with_paths(
    data: Dict[str, Any],
    json_paths: Optional[List[str]] = None,
    indent: int = 2,
) -> None:
    """
    Prettyprint JSON with optional specific paths on single lines.

    Args:
        data (Dict[str, Any]): The JSON data to prettyprint.
        json_paths (Optional[List[str]]): The JSON paths to print on single lines (optional).
        indent (int): The indentation level.

    Returns:
        None
    """
    paths: List[List[str]] = [[]]
    if json_paths is not None:
        paths = [json_path_to_list(path) for path in json_paths]

    logger.debug(f"Printing JSON with paths: {paths}")

    def format_value(value: str, current_path: List[str], current_indent: int) -> str:
        logger.debug(f"format_value: {current_path}, {current_indent}")
        if path_in_paths(current_path, paths):
            logger.info(f"Printing {current_path} on single line")
            return json.dumps(value, separators=(",", ":"))
        elif isinstance(value, dict):
            return print_dict(value, current_path, current_indent + indent)
        elif isinstance(value, list):
            return print_list(value, current_path, current_indent + indent)
        else:
            return json.dumps(value)

    def print_dict(d: Dict[str, Any], current_path: List[str], current_indent: int) -> str:
        if not d:
            return "{}"

        lines = ["{"]

        for i, (key, value) in enumerate(d.items()):
            new_path = current_path + [key]
            formatted_value = format_value(value, new_path, current_indent)
            lines.append(f'{" " * current_indent}"{key}": {formatted_value}{"," if i < len(d) - 1 else ""}')
        lines.append(" " * (current_indent - indent) + "}")

        return "\n".join(lines)

    def print_list(lst: List[str], current_path: List[str], current_indent: int) -> str:
        if not lst:
            return "[]"

        if path_in_paths(current_path, paths):
            return json.dumps(lst, separators=(",", ":"))

        lines = ["["]
        for i, item in enumerate(lst):
            new_path = current_path + [str(i)]
            formatted_item = format_value(item, new_path, current_indent)
            lines.append(f'{" " * current_indent}{formatted_item}{"," if i < len(lst) - 1 else ""}')
        lines.append(" " * (current_indent - indent) + "]")

        return "\n".join(lines)

    print(print_dict(data, [], indent))


def main() -> None:
    parser = argparse.ArgumentParser(description="JSON Prettyprint with optional specific paths on single lines")
    parser.add_argument("input_file", help="Input JSON file")
    parser.add_argument("output_file", nargs="*", help="Output files, use - for stdout (default: -)")
    parser.add_argument("--paths", nargs="*", help="JSON paths to print on single lines (optional)")
    parser.add_argument("--format", choices=["json"], default="json", help="Output format (only JSON supported)")
    parser.add_argument("-v", "--verbose", action="count", default=0, help="Increase verbosity")
    parser.add_argument("--indent", type=int, default=2, help="Indentation level")
    args = parser.parse_args()

    output = ["-"] if not args.output_file else args.output_file

    verbose_levels = [logging.WARNING, logging.INFO, logging.DEBUG]

    if args.verbose >= len(verbose_levels):
        logging_level = logging.DEBUG
    else:
        logging_level = verbose_levels[args.verbose]

    logging.basicConfig(level=logging_level)

    logger.info(f"Input file: {args.input_file}")
    logger.info(f"Paths: {args.paths}")
    logger.info(f"Format: {args.format}")
    logger.info(f"Indent: {args.indent}")

    with open(args.input_file, "r") as f:
        data = json.load(f)

    print_json_with_paths(data, args.paths, args.indent)


if __name__ == "__main__":
    main()
