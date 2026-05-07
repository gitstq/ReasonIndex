"""Tests for ReasonIndex - document parsers."""

import os
import sys
import json
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from reasonindex.parsers import (
    parse_document, get_parser, TextParser, MarkdownParser,
    JsonParser, CsvParser, HtmlParser, CodeParser,
)
from reasonindex.utils.text_utils import clean_text, tokenize, compute_tf, compute_idf


class TestTextUtils(unittest.TestCase):
    """Test text utility functions."""

    def test_clean_text(self):
        self.assertEqual(clean_text(""), "")
        self.assertEqual(clean_text("  hello   world  "), "hello world")
        self.assertIn("line1", clean_text("line1\n\n\n\nline2"))

    def test_tokenize(self):
        tokens = tokenize("Hello World! This is a test.")
        self.assertIn("hello", tokens)
        self.assertIn("world", tokens)
        self.assertIn("test", tokens)

    def test_compute_tf(self):
        tf = compute_tf(["hello", "world", "hello"])
        self.assertAlmostEqual(tf["hello"], 2/3)
        self.assertAlmostEqual(tf["world"], 1/3)

    def test_compute_idf(self):
        idf = compute_idf([["hello", "world"], ["hello", "foo"]])
        self.assertIn("hello", idf)
        self.assertIn("world", idf)
        self.assertIn("foo", idf)


class TestTextParser(unittest.TestCase):
    """Test plain text parser."""

    def setUp(self):
        self.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        )
        self.tmpfile.write("Hello World\nThis is a test document.\nMultiple lines.")
        self.tmpfile.close()
        self.filepath = self.tmpfile.name

    def tearDown(self):
        os.unlink(self.filepath)

    def test_parse(self):
        result = parse_document(self.filepath)
        self.assertIn("Hello World", result["text"])
        self.assertEqual(result["metadata"]["format"], "text")

    def test_can_parse(self):
        self.assertTrue(TextParser.can_parse(self.filepath))
        self.assertFalse(TextParser.can_parse("test.json"))


class TestMarkdownParser(unittest.TestCase):
    """Test Markdown parser."""

    def setUp(self):
        self.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".md", delete=False, encoding="utf-8"
        )
        self.tmpfile.write("# Title\n\n## Section\n\nSome content here.\n\n[link](url)")
        self.tmpfile.close()
        self.filepath = self.tmpfile.name

    def tearDown(self):
        os.unlink(self.filepath)

    def test_parse(self):
        result = parse_document(self.filepath)
        self.assertIn("Title", result["text"])
        self.assertIn("Some content here", result["text"])
        self.assertEqual(result["metadata"]["format"], "markdown")
        self.assertTrue(result["metadata"]["heading_count"] >= 2)


class TestJsonParser(unittest.TestCase):
    """Test JSON parser."""

    def setUp(self):
        self.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        )
        json.dump({"name": "test", "value": 42, "items": ["a", "b"]}, self.tmpfile)
        self.tmpfile.close()
        self.filepath = self.tmpfile.name

    def tearDown(self):
        os.unlink(self.filepath)

    def test_parse(self):
        result = parse_document(self.filepath)
        self.assertIn("test", result["text"])
        self.assertEqual(result["metadata"]["format"], "json")
        self.assertEqual(result["metadata"]["type"], "dict")


class TestCsvParser(unittest.TestCase):
    """Test CSV parser."""

    def setUp(self):
        self.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, encoding="utf-8", newline=""
        )
        self.tmpfile.write("name,age,city\nAlice,30,Beijing\nBob,25,Shanghai\n")
        self.tmpfile.close()
        self.filepath = self.tmpfile.name

    def tearDown(self):
        os.unlink(self.filepath)

    def test_parse(self):
        result = parse_document(self.filepath)
        self.assertIn("Alice", result["text"])
        self.assertIn("Beijing", result["text"])
        self.assertEqual(result["metadata"]["format"], "csv")
        self.assertEqual(result["metadata"]["row_count"], 3)
        self.assertEqual(result["metadata"]["column_count"], 3)


class TestHtmlParser(unittest.TestCase):
    """Test HTML parser."""

    def setUp(self):
        self.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".html", delete=False, encoding="utf-8"
        )
        self.tmpfile.write(
            "<html><head><title>Test Page</title></head>"
            "<body><h1>Hello</h1><p>Content here</p>"
            "<script>var x = 1;</script></body></html>"
        )
        self.tmpfile.close()
        self.filepath = self.tmpfile.name

    def tearDown(self):
        os.unlink(self.filepath)

    def test_parse(self):
        result = parse_document(self.filepath)
        self.assertIn("Hello", result["text"])
        self.assertNotIn("var x = 1", result["text"])
        self.assertEqual(result["metadata"]["title"], "Test Page")


class TestCodeParser(unittest.TestCase):
    """Test code parser."""

    def setUp(self):
        self.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".py", delete=False, encoding="utf-8"
        )
        self.tmpfile.write(
            '"""Module docstring."""\n'
            "# This is a comment\n"
            "class MyClass:\n"
            '    """Class docstring."""\n'
            "    def my_function(self):\n"
            "        # Inline comment\n"
            "        pass\n"
        )
        self.tmpfile.close()
        self.filepath = self.tmpfile.name

    def tearDown(self):
        os.unlink(self.filepath)

    def test_parse(self):
        result = parse_document(self.filepath)
        self.assertIn("Module docstring", result["text"])
        self.assertIn("This is a comment", result["text"])
        self.assertEqual(result["metadata"]["format"], "code")
        self.assertEqual(result["metadata"]["language"], "py")


class TestUnsupportedFormat(unittest.TestCase):
    """Test unsupported file format."""

    def test_unsupported(self):
        with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
            f.write(b"test")
            filepath = f.name
        try:
            with self.assertRaises(ValueError):
                parse_document(filepath)
        finally:
            os.unlink(filepath)


if __name__ == "__main__":
    unittest.main()
