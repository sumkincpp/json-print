import argparse
import io
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, TextIO

from .paths import (
    json_path_in_paths,
    json_path_to_list,
    matched_sub_paths,
)

logger = logging.getLogger(__name__)


class JSONFormatter:
    def __init__(self, fd: TextIO, json_paths: Optional[List[str]] = None, indent: int = 2):
        self.fd = fd
        self.json_paths = json_paths
        self.indent = indent

    def format(self, data: Any):
        paths: List[List[str]] = [[]]
        if self.json_paths is not None:
            paths = [json_path_to_list(path) for path in self.json_paths]

        logger.info(f"Printing JSON with paths: {paths}")

        self.format_value(data, paths, 0)

    def format_value(self, value: Any, current_paths: List[List[str]], current_indent: int):
        logger.debug(f"format_value: {current_paths}, {value}")
        if json_path_in_paths([], current_paths):
            logger.info("Printing on single line")
            json.dump(value, self.fd, separators=(",", ":"))
        elif isinstance(value, dict):
            self.format_dict(value, current_paths, current_indent + self.indent)
        elif isinstance(value, list):
            self.format_list(value, current_paths, current_indent + self.indent)
        else:
            self.fd.write(json.dumps(value, separators=(",", ":")))

    def format_dict(self, d: Dict[str, Any], current_paths: List[List[str]], current_indent: int):
        if not d:
            self.fd.write("{}")
            return

        self.fd.write("{\n")

        for i, (key, value) in enumerate(d.items()):
            remains_paths = matched_sub_paths([key], current_paths)

            logger.debug(f"format_dict: {key}, {current_paths}, {remains_paths}")

            self.fd.write(f'{" " * current_indent}"{key}": ')
            self.format_value(value, remains_paths, current_indent)

            self.fd.write(",\n" if i < len(d) - 1 else "\n")

        self.fd.write(" " * (current_indent - self.indent) + "}")

    def format_list(self, lst: List[str], current_paths: List[List[str]], current_indent: int):
        if not lst:
            self.fd.write("[]")
            return

        self.fd.write("[\n")
        for i, value in enumerate(lst):
            self.fd.write(f'{" " * current_indent}')

            logger.debug(f"format_list: {[str(i)]}, {current_paths}")

            remains_paths = matched_sub_paths([str(i)], current_paths)

            self.format_value(value, remains_paths, current_indent)

            self.fd.write(",\n" if i < len(lst) - 1 else "\n")

        self.fd.write(" " * (current_indent - self.indent) + "]")


# def print_json_with_paths(
#     fd: TextIO,
#     data: Dict[str, Any],
#     json_paths: Optional[List[str]] = None,
#     indent: int = 2,
# ):
#     """
#     Prettyprint JSON with optional specific paths on single lines.

#     Args:
#         data (Dict[str, Any]): The JSON data to prettyprint.
#         json_paths (Optional[List[str]]): The JSON paths to print on single lines (optional).
#         indent (int): The indentation level.

#     Returns:
#         None
#     """
#     paths: List[List[str]] = [[]]
#     if json_paths is not None:
#         paths = [json_path_to_list(path) for path in json_paths]

#     logger.info(f"Printing JSON with paths: {paths}")

#     def format_value(value: Any, current_paths: List[List[str]], current_indent: int):
#         logger.debug(f"format_value: {current_paths}, {value}")
#         if json_path_in_paths([], current_paths):
#             logger.info("Printing on single line")
#             json.dump(value, fd, separators=(",", ":"))
#         elif isinstance(value, dict):
#             format_dict(value, current_paths, current_indent + indent)
#         elif isinstance(value, list):
#             format_list(value, current_paths, current_indent + indent)
#         else:
#             fd.write(json.dumps(value, separators=(",", ":")))

#     def format_dict(d: Dict[str, Any], current_paths: List[List[str]], current_indent: int):
#         if not d:
#             fd.write("{}")
#             return

#         fd.write("{\n")

#         for i, (key, value) in enumerate(d.items()):
#             remains_paths = matched_sub_paths([key], current_paths)

#             logger.debug(f"format_dict: {key}, {current_paths}, {remains_paths}")

#             fd.write(f'{" " * current_indent}"{key}": ')
#             format_value(value, remains_paths, current_indent)

#             fd.write(",\n" if i < len(d) - 1 else "\n")

#         fd.write(" " * (current_indent - indent) + "}")

#         return

#     def format_list(lst: List[str], current_paths: List[List[str]], current_indent: int):
#         if not lst:
#             fd.write("[]")
#             return

#         fd.write("[\n")
#         for i, value in enumerate(lst):
#             fd.write(f'{" " * current_indent}')

#             logger.debug(f"format_list: {[str(i)]}, {current_paths}")

#             remains_paths = matched_sub_paths([str(i)], current_paths)

#             format_value(value, remains_paths, current_indent)

#             fd.write(",\n" if i < len(lst) - 1 else "\n")

#         fd.write(" " * (current_indent - indent) + "]")

#     format_value(data, paths, 0)


def format_json_with_paths(data: Dict[str, Any], json_paths: Optional[List[str]] = None, indent: int = 2) -> str:
    output_fd = io.StringIO()

    JSONFormatter(output_fd, json_paths, indent).format(data)

    return output_fd.getvalue()


def print_json_with_paths(fd: TextIO, data: Dict[str, Any], json_paths: Optional[List[str]] = None, indent: int = 2) -> None:
    JSONFormatter(fd, json_paths, indent).format(data)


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
