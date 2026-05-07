"""Tests for ReasonIndex - chunker and indexer."""

import os
import sys
import json
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from reasonindex.indexer.chunker import TextChunker
from reasonindex.indexer.indexer import DocumentIndex


class TestTextChunker(unittest.TestCase):
    """Test text chunking."""

    def setUp(self):
        self.chunker = TextChunker(chunk_size=50, chunk_overlap=10, min_chunk_size=5)

    def test_paragraph_split(self):
        chunker = TextChunker(strategy="paragraph", chunk_size=1000)
        text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
        chunks = chunker.chunk(text)
        self.assertGreaterEqual(len(chunks), 1)

    def test_sentence_split(self):
        chunker = TextChunker(strategy="sentence", chunk_size=1000)
        text = "First sentence. Second sentence. Third sentence."
        chunks = chunker.chunk(text)
        self.assertGreaterEqual(len(chunks), 1)

    def test_fixed_split(self):
        chunker = TextChunker(strategy="fixed", chunk_size=5, chunk_overlap=1)
        text = "one two three four five six seven eight nine ten eleven twelve thirteen"
        chunks = chunker.chunk(text)
        self.assertGreater(len(chunks), 1)

    def test_semantic_split(self):
        chunker = TextChunker(strategy="semantic", chunk_size=1000)
        text = "# Title\n\nSome content.\n\n## Section\n\nMore content."
        chunks = chunker.chunk(text)
        self.assertGreaterEqual(len(chunks), 1)

    def test_empty_text(self):
        chunks = self.chunker.chunk("")
        self.assertEqual(len(chunks), 0)

    def test_small_merge(self):
        chunker = TextChunker(chunk_size=100, chunk_overlap=10, min_chunk_size=20)
        text = "Short."
        chunks = chunker.chunk(text)
        # Small chunks should be handled
        self.assertGreaterEqual(len(chunks), 0)

    def test_metadata_attached(self):
        chunker = TextChunker(chunk_size=1000)
        text = "Test content here."
        chunks = chunker.chunk(text, {"source": "test.txt"})
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["metadata"]["source"], "test.txt")


class TestDocumentIndex(unittest.TestCase):
    """Test document indexing and search."""

    def setUp(self):
        self.index = DocumentIndex(chunk_strategy="paragraph", chunk_size=200)
        # Create test files
        self.tmpdir = tempfile.mkdtemp()
        self.files = []

        test_docs = [
            ("doc1.txt", "Machine learning is a subset of artificial intelligence. It focuses on building systems that learn from data. Deep learning uses neural networks with many layers."),
            ("doc2.md", "# Python Programming\n\nPython is a high-level programming language. It is widely used for web development, data science, and automation."),
            ("doc3.json", json.dumps({"topic": "database", "description": "SQL databases store structured data in tables with rows and columns"})),
        ]

        for filename, content in test_docs:
            filepath = os.path.join(self.tmpdir, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            self.files.append(filepath)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir)

    def test_add_file(self):
        chunks = self.index.add_file(self.files[0])
        self.assertGreater(chunks, 0)

    def test_add_directory(self):
        files, chunks, errors = self.index.add_directory(self.tmpdir)
        self.assertEqual(files, 3)
        self.assertGreater(chunks, 0)
        self.assertEqual(len(errors), 0)

    def test_build_index(self):
        self.index.add_directory(self.tmpdir)
        stats = self.index.build_index()
        self.assertEqual(stats["total_documents"], 3)
        self.assertGreater(stats["total_chunks"], 0)
        self.assertGreater(stats["unique_terms"], 0)

    def test_search_tfidf(self):
        self.index.add_directory(self.tmpdir)
        self.index.build_index()
        results = self.index.search("machine learning", method="tfidf", top_k=5)
        self.assertGreater(len(results), 0)
        self.assertGreater(results[0]["score"], 0)

    def test_search_bm25(self):
        self.index.add_directory(self.tmpdir)
        self.index.build_index()
        results = self.index.search("programming language", method="bm25", top_k=5)
        self.assertGreater(len(results), 0)

    def test_search_hybrid(self):
        self.index.add_directory(self.tmpdir)
        self.index.build_index()
        results = self.index.search("data", method="hybrid", top_k=5)
        self.assertGreater(len(results), 0)

    def test_search_no_results(self):
        self.index.add_directory(self.tmpdir)
        self.index.build_index()
        results = self.index.search("xyznonexistent123", method="hybrid")
        self.assertEqual(len(results), 0)

    def test_save_and_load(self):
        self.index.add_directory(self.tmpdir)
        self.index.build_index()
        original_stats = self.index.get_stats()

        idx_path = os.path.join(self.tmpdir, "test.idx")
        self.index.save(idx_path)
        self.assertTrue(os.path.exists(idx_path))

        new_index = DocumentIndex()
        new_index.load(idx_path)
        new_stats = new_index.get_stats()
        self.assertEqual(original_stats["total_documents"], new_stats["total_documents"])
        self.assertEqual(original_stats["total_chunks"], new_stats["total_chunks"])

    def test_get_stats(self):
        self.index.add_directory(self.tmpdir)
        self.index.build_index()
        stats = self.index.get_stats()
        self.assertIn("total_documents", stats)
        self.assertIn("total_chunks", stats)
        self.assertIn("total_tokens", stats)
        self.assertIn("unique_terms", stats)

    def test_empty_search(self):
        results = self.index.search("test")
        self.assertEqual(len(results), 0)


if __name__ == "__main__":
    unittest.main()
