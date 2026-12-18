"""CLI tool for translating educational config language to YAML."""
import argparse
import os
import sys

import yaml
from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
BINARY_BASE = 2

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAMMAR_PATH = os.path.join(BASE_DIR, "grammar.lark")

with open(GRAMMAR_PATH, "r", encoding="utf-8") as grammar_file:
    GRAMMAR = grammar_file.read()


class ConfigTransformer(Transformer):
    """Transforms the parse tree into evaluated Python objects."""

    def __init__(self):
        """Initializes the transformer with an empty context."""
        super().__init__()
        self.context = {}

    def start(self, items):
        """Filters out constant definitions from the final output."""
        return [item for item in items if item is not None]

    def constant_def(self, items):
        """Stores a constant in the evaluation context."""
        name = str(items[0])
        value = items[1]
        self.context[name] = value
        return None

    def number(self, items):
        """Converts a binary string to an integer."""
        return int(str(items[0]), BINARY_BASE)

    def string(self, items):
        """Extracts string content from q(...)."""
        raw = str(items[0])
        return raw[2:-1]

    def array(self, items):
        """Returns a list of evaluated values."""
        return list(items)

    def expression(self, items):
        """Extracts evaluated expression value."""
        return items[0]

    def add(self, items):
        """Evaluates addition."""
        return items[0] + items[1]

    def sub(self, items):
        """Evaluates subtraction."""
        return items[0] - items[1]

    def var(self, items):
        """Returns the value of a variable from the context."""
        name = str(items[0])
        if name not in self.context:
            raise ValueError(f"Undefined variable: {name}")
        return self.context[name]

    def print_func(self, items):
        """Prints the evaluated argument to stderr and returns it."""
        val = items[-1]
        print(val, file=sys.stderr)
        return val


def main():
    """Main entry point for the CLI tool."""
    parser = argparse.ArgumentParser(
        description="Translate config language to YAML"
    )
    parser.add_argument(
        "-i", "--input", required=True, help="Path to the input file"
    )
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Error: File not found: {args.input}", file=sys.stderr)
        sys.exit(EXIT_FAILURE)

    try:
        lark_parser = Lark(GRAMMAR, parser="lalr")
        tree = lark_parser.parse(text)
        transformer = ConfigTransformer()
        result = transformer.transform(tree)

        yaml_output = yaml.dump(
            result, default_flow_style=False, allow_unicode=True
        )
        sys.stdout.write(yaml_output)
        sys.exit(EXIT_SUCCESS)
    except UnexpectedInput as e:
        print(f"Syntax error: {e}", file=sys.stderr)
        sys.exit(EXIT_FAILURE)
    except VisitError as e:
        orig = e.orig_exc
        print(f"Semantic error: {orig}", file=sys.stderr)
        sys.exit(EXIT_FAILURE)


if __name__ == "__main__":
    main()