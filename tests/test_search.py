"""Tests for ReasonIndex - search engine."""

import os
import sys
import json
import tempfile
import shutil
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from reasonindex.indexer.indexer import DocumentIndex
from reasonindex.search.engine import SearchEngine


class TestSearchEngine(unittest.TestCase):
    """Test search engine functionality."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.index = DocumentIndex(chunk_strategy="paragraph", chunk_size=200)

        test_docs = [
            ("ai.txt", "Artificial intelligence and machine learning are transforming industries. Neural networks power deep learning systems."),
            ("web.txt", "Web development uses HTML, CSS, and JavaScript. React and Vue are popular frontend frameworks."),
            ("db.txt", "Databases store and retrieve data efficiently. SQL is the standard query language for relational databases."),
        ]

        for filename, content in test_docs:
            filepath = os.path.join(self.tmpdir, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            self.index.add_file(filepath)

        self.index.build_index()
        self.engine = SearchEngine(self.index)

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_basic_search(self):
        results = self.engine.search("machine learning")
        self.assertGreater(len(results), 0)

    def test_tfidf_method(self):
        results = self.engine.search("neural networks", method="tfidf")
        self.assertGreater(len(results), 0)

    def test_bm25_method(self):
        results = self.engine.search("web development", method="bm25")
        self.assertGreater(len(results), 0)

    def test_hybrid_method(self):
        results = self.engine.search("database query", method="hybrid")
        self.assertGreater(len(results), 0)

    def test_min_score_filter(self):
        results = self.engine.search("xyznonexistent", min_score=0.1)
        self.assertEqual(len(results), 0)

    def test_doc_filter(self):
        results = self.engine.search("learning", doc_filter=os.path.join(self.tmpdir, "ai.txt"))
        for r in results:
            self.assertEqual(r["doc_id"], os.path.join(self.tmpdir, "ai.txt"))

    def test_format_results(self):
        results = self.engine.search("AI")
        formatted = self.engine.format_results(results, "AI")
        self.assertIn("result", formatted.lower() or "found")

    def test_score_bar(self):
        bar = self.engine._score_bar(1.5)
        self.assertIn("█", bar)
        self.assertIn("░", bar)


if __name__ == "__main__":
    unittest.main()
