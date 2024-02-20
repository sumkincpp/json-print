import argparse
import json
import sys
from typing import IO, Any, List

from attr import dataclass


def pretty_print(filename: str, paths: List[str]) -> None:
    with open(filename, "r") as fd:
        data = json.load(fd)

    pprint_json(data, paths, indent=4)


@dataclass
class JSONLine:
    value: Any


def pprint_json(data, paths: List[str], **kwargs) -> None:
    # Replace the paths with JSONLine objects
    for path in paths:
        value = data
        try:
            for key in path.split("."):
                value = value[key]
            if isinstance(value, list):
                for i, item in enumerate(value):
                    value[i] = JSONLine(item)
        except (KeyError, TypeError):
            data[path] = None

    custom_json_dumps(sys.stdout, data, **kwargs)


def custom_json_dumps(fd: IO, data, level=0, **kwargs) -> None:
    """Print a JSON-like structure to a file descriptor

    JSONLine objects are serialized without indentation
    """
    indent = kwargs.get("indent", 0)
    if not data:
        # Empty objects are printed on a single line
        fd.write(json.dumps(data, **kwargs))
    elif isinstance(data, dict):
        fd.write("{")
        for k, v in data.items():
            fd.write(f"\n{indent * (level + 1) * ' '}{json.dumps(k)}: ")
            custom_json_dumps(fd, v, level + 1, **kwargs)
        fd.write(f"\n{indent * level * ' '}" + "}")
    elif isinstance(data, list):
        # Non-empty lists are printed with one item per line
        fd.write("[")
        for v in data[:-1]:
            fd.write(f"\n{indent * (level + 1) * ' '}")
            custom_json_dumps(fd, v, level + 1, **kwargs)
            fd.write(",")

        fd.write(f"\n{indent * (level + 1) * ' '}")
        custom_json_dumps(fd, data[-1], level + 1, **kwargs)

        fd.write(f"\n{indent * level * ' '}]")
    elif isinstance(data, JSONLine):
        new_kwargs = kwargs.copy()
        new_kwargs["indent"] = None
        fd.write(json.dumps(data.value, **new_kwargs))
    else:
        # JSONLine and simple types are handled by the default json.dumps
        fd.write(json.dumps(data, **kwargs))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename", help="the file to pretty-print")
    parser.add_argument("--path", help="the path to print", action="append")

    args = parser.parse_args()

    pretty_print(args.filename, args.path or [])


if __name__ == "__main__":
    main()
