import argparse
import io
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, TextIO

from .paths import json_path_in_path, json_path_in_paths, json_path_to_list

logger = logging.getLogger(__name__)


def print_json_with_paths(
    fd: TextIO,
    data: Dict[str, Any],
    json_paths: Optional[List[str]] = None,
    indent: int = 2,
):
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

    logger.info(f"Printing JSON with paths: {paths}")

    def format_value(value: Any, current_path: List[str], current_indent: int):
        logger.debug(f"format_value: {current_path}, {current_indent}")
        if json_path_in_paths(current_path, paths):
            logger.info(f"Printing {current_path} on single line")
            json.dump(value, fd, separators=(",", ":"))
        elif isinstance(value, dict):
            format_dict(value, current_path, current_indent + indent)
        elif isinstance(value, list):
            format_list(value, current_path, current_indent + indent)
        else:
            fd.write(json.dumps(value, separators=(",", ":")))

    def format_dict(d: Dict[str, Any], current_path: List[str], current_indent: int):
        if not d:
            fd.write("{}")
            return

        fd.write("{\n")

        for i, (key, value) in enumerate(d.items()):
            new_path = current_path + [key]
            fd.write(f'{" " * current_indent}"{key}": ')
            format_value(value, new_path, current_indent)
            fd.write(",\n" if i < len(d) - 1 else "\n")

        fd.write(" " * (current_indent - indent) + "}")

        return

    def format_list(lst: List[str], current_path: List[str], current_indent: int):
        if not lst:
            fd.write("[]")
            return

        if json_path_in_paths(current_path, paths):
            json.dump(lst, fd, separators=(",", ":"))
            return

        # when star is used in path, print all items in list on single line
        is_in_subpath = False
        for path in paths:
            if path[-1] == "*" and json_path_in_path(current_path, path):
                is_in_subpath = True
                break

        fd.write("[\n")
        for i, item in enumerate(lst):
            fd.write(f'{" " * current_indent}')

            new_path = current_path + [str(i)]

            if is_in_subpath:
                json.dump(item, fd, separators=(",", ":"))
            else:
                format_value(item, new_path, current_indent)

            fd.write(",\n" if i < len(lst) - 1 else "\n")

        fd.write(" " * (current_indent - indent) + "]")

    format_value(data, [], 0)


def format_json_with_paths(data: Dict[str, Any], json_paths: Optional[List[str]] = None, indent: int = 2) -> str:
    output_fd = io.StringIO()

    print_json_with_paths(output_fd, data, json_paths, indent)
    return output_fd.getvalue()


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="JSON Prettyprint with optional specific paths on single lines")
    parser.add_argument("input_file", help="Input JSON file")
    parser.add_argument("output_file", nargs="*", help="Output files, use - for stdout (default: -)")
    parser.add_argument("--paths", nargs="*", help="JSON paths to print on single lines (optional)", action="extend")
    parser.add_argument("--format", choices=["json"], default="json", help="Output format (only JSON supported)")
    parser.add_argument("-v", "--verbose", action="count", default=0, help="Increase verbosity")
    parser.add_argument("--indent", type=int, default=2, help="Indentation level")
    args = parser.parse_args(argv)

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

    for filename in output:
        if filename == "-":
            print_json_with_paths(sys.stdout, data, args.paths, args.indent)
        else:
            output_dir = Path(filename).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            with open(filename, "w") as f:
                print_json_with_paths(f, data, args.paths, args.indent)


if __name__ == "__main__":
    main()
