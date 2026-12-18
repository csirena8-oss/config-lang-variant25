"""Tests for the config language transformer."""
import pytest
from lark import Lark
from lark.exceptions import VisitError
from src.main import ConfigTransformer, GRAMMAR


@pytest.fixture
def transformer():
    """Provides a fresh ConfigTransformer instance."""
    return ConfigTransformer()


@pytest.fixture
def parser():
    """Provides a fresh Lark parser instance."""
    return Lark(GRAMMAR, parser="lalr")


def test_binary_number(parser, transformer):
    """Tests binary number conversion."""
    tree = parser.parse("0b101")
    result = transformer.transform(tree)
    assert result == [5]


def test_string(parser, transformer):
    """Tests string extraction."""
    tree = parser.parse("q(hello world)")
    result = transformer.transform(tree)
    assert result == ["hello world"]


def test_nested_array(parser, transformer):
    """Tests nested array evaluation."""
    text = "[0b1; [0b10; q(nested)]]"
    tree = parser.parse(text)
    result = transformer.transform(tree)
    assert result == [[1, [2, "nested"]]]


def test_constant_def_and_add(parser, transformer):
    """Tests constant definition and addition."""
    text = "(def val 0b10) #{val + 0b1}"
    tree = parser.parse(text)
    result = transformer.transform(tree)
    assert result == [3]


def test_subtraction(parser, transformer):
    """Tests subtraction evaluation."""
    text = "#{0b11 - 0b1}"
    tree = parser.parse(text)
    result = transformer.transform(tree)
    assert result == [2]


def test_print_func(parser, transformer, capsys):
    """Tests print function writing to stderr."""
    text = "#{print(0b101) + 0b1}"
    tree = parser.parse(text)
    result = transformer.transform(tree)
    assert result == [6]
    captured = capsys.readouterr()
    assert captured.err.strip() == "5"


def test_undefined_variable(parser, transformer):
    """Tests error on undefined variable."""
    tree = parser.parse("#{unknown + 0b1}")
    with pytest.raises(VisitError) as exc_info:
        transformer.transform(tree)
    assert "Undefined variable" in str(exc_info.value.orig_exc)


def test_syntax_error(parser):
    """Tests syntax error detection."""
    with pytest.raises(Exception):
        parser.parse("(def x 0b1")