"""Document indexer - builds inverted index from document chunks."""

import json
import os
import time
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict

from ..parsers import parse_document, get_parser
from ..utils.text_utils import tokenize, compute_tf, compute_idf, format_size, format_time
from .chunker import TextChunker


class DocumentIndex:
    """Inverted index for document chunks with TF-IDF and BM25 scoring."""

    def __init__(
        self,
        chunk_strategy: str = "semantic",
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ):
        """Initialize the document index.

        Args:
            chunk_strategy: Chunking strategy (paragraph, sentence, fixed, semantic).
            chunk_size: Maximum tokens per chunk.
            chunk_overlap: Overlapping tokens between chunks.
        """
        self.chunker = TextChunker(
            strategy=chunk_strategy,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        self.chunks: List[Dict[str, Any]] = []
        self.documents: Dict[str, Dict[str, Any]] = {}
        self.inverted_index: Dict[str, List[int]] = defaultdict(list)
        self.idf: Dict[str, float] = {}
        self.avg_doc_length: float = 0.0
        self.total_tokens: int = 0
        self.index_time: float = 0.0

    def add_file(self, filepath: str) -> int:
        """Add a single file to the index.

        Args:
            filepath: Path to the document file.

        Returns:
            Number of chunks created from this document.

        Raises:
            ValueError: If file format is not supported.
        """
        result = parse_document(filepath)
        text = result["text"]
        metadata = result["metadata"]

        if not text.strip():
            return 0

        # Create chunks
        chunks = self.chunker.chunk(text, metadata)
        if not chunks:
            return 0

        # Register document
        doc_id = filepath
        self.documents[doc_id] = {
            "filepath": filepath,
            "metadata": metadata,
            "chunk_count": len(chunks),
            "chunk_indices": [c["index"] for c in chunks],
        }

        # Add chunks to index
        start_idx = len(self.chunks)
        for chunk in chunks:
            chunk["doc_id"] = doc_id
            chunk["global_index"] = start_idx + chunk["index"]
            self.chunks.append(chunk)

        return len(chunks)

    def add_directory(
        self,
        dirpath: str,
        recursive: bool = True,
        extensions: Optional[List[str]] = None,
    ) -> Tuple[int, int, List[str]]:
        """Add all supported files from a directory.

        Args:
            dirpath: Path to the directory.
            recursive: Whether to search subdirectories.
            extensions: Optional list of file extensions to include.

        Returns:
            Tuple of (files_processed, total_chunks, errors).
        """
        files_processed = 0
        total_chunks = 0
        errors = []

        if not os.path.isdir(dirpath):
            errors.append(f"Directory not found: {dirpath}")
            return 0, 0, errors

        if recursive:
            walk = os.walk(dirpath)
        else:
            top = next(os.walk(dirpath), ([], [], []))
            walk = [(dirpath, [], top[2])]

        for root, dirs, filenames in walk:
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for filename in sorted(filenames):
                if filename.startswith("."):
                    continue
                filepath = os.path.join(root, filename)
                if extensions:
                    ext = os.path.splitext(filename)[1].lower()
                    if ext not in extensions:
                        continue
                try:
                    chunks = self.add_file(filepath)
                    if chunks > 0:
                        files_processed += 1
                        total_chunks += chunks
                except Exception as e:
                    errors.append(f"{filepath}: {str(e)}")

        return files_processed, total_chunks, errors

    def build_index(self) -> Dict[str, Any]:
        """Build the inverted index and compute IDF scores.

        Returns:
            Statistics about the built index.
        """
        start_time = time.time()

        # Build inverted index
        self.inverted_index = defaultdict(list)
        all_token_lists = []

        for i, chunk in enumerate(self.chunks):
            tokens = chunk["tokens"]
            all_token_lists.append(tokens)
            seen = set()
            for token in tokens:
                if token not in seen:
                    self.inverted_index[token].append(i)
                    seen.add(token)

        # Compute IDF
        self.idf = compute_idf(all_token_lists)

        # Compute average document length
        if self.chunks:
            self.avg_doc_length = sum(len(c["tokens"]) for c in self.chunks) / len(self.chunks)
        else:
            self.avg_doc_length = 0.0

        self.total_tokens = sum(len(c["tokens"]) for c in self.chunks)
        self.index_time = time.time() - start_time

        return self.get_stats()

    def search(
        self,
        query: str,
        top_k: int = 10,
        method: str = "hybrid",
        bm25_k1: float = 1.5,
        bm25_b: float = 0.75,
    ) -> List[Dict[str, Any]]:
        """Search the index for relevant chunks.

        Args:
            query: Search query string.
            top_k: Number of top results to return.
            method: Search method - 'tfidf', 'bm25', or 'hybrid'.
            bm25_k1: BM25 k1 parameter.
            bm25_b: BM25 b parameter.

        Returns:
            List of result dicts sorted by relevance score.
        """
        if not self.chunks or not self.idf:
            return []

        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        # Find candidate chunks using inverted index
        candidate_indices = set()
        for qt in query_tokens:
            if qt in self.inverted_index:
                candidate_indices.update(self.inverted_index[qt])

        if not candidate_indices:
            return []

        # Score candidates
        scored = []
        for idx in candidate_indices:
            chunk = self.chunks[idx]
            doc_tokens = chunk["tokens"]

            if method == "tfidf":
                score = self._tfidf_score(query_tokens, doc_tokens)
            elif method == "bm25":
                score = self._bm25_score(query_tokens, doc_tokens, bm25_k1, bm25_b)
            elif method == "hybrid":
                tfidf = self._tfidf_score(query_tokens, doc_tokens)
                bm25 = self._bm25_score(query_tokens, doc_tokens, bm25_k1, bm25_b)
                # Boost: add reasoning-based coverage score
                coverage = self._coverage_score(query_tokens, doc_tokens)
                score = 0.4 * tfidf + 0.4 * bm25 + 0.2 * coverage
            else:
                score = self._tfidf_score(query_tokens, doc_tokens)

            if score > 0:
                scored.append({
                    "score": round(score, 4),
                    "text": chunk["text"],
                    "doc_id": chunk["doc_id"],
                    "chunk_index": chunk["index"],
                    "global_index": chunk["global_index"],
                    "metadata": chunk.get("metadata", {}),
                    "token_count": len(doc_tokens),
                })

        # Sort by score descending
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

    def _tfidf_score(self, query_tokens: List[str], doc_tokens: List[str]) -> float:
        """Compute TF-IDF score."""
        doc_tf = compute_tf(doc_tokens)
        score = 0.0
        for qt in query_tokens:
            tf = doc_tf.get(qt, 0)
            idf = self.idf.get(qt, 0)
            score += tf * idf
        return score

    def _bm25_score(
        self, query_tokens: List[str], doc_tokens: List[str],
        k1: float = 1.5, b: float = 0.75,
    ) -> float:
        """Compute BM25 score."""
        from ..utils.text_utils import compute_bm25_score as _bm25
        return _bm25(query_tokens, doc_tokens, self.idf, self.avg_doc_length, k1, b)

    def _coverage_score(self, query_tokens: List[str], doc_tokens: List[str]) -> float:
        """Compute query coverage score (what fraction of query terms appear)."""
        if not query_tokens:
            return 0.0
        doc_set = set(doc_tokens)
        matched = sum(1 for qt in query_tokens if qt in doc_set)
        return matched / len(query_tokens)

    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        return {
            "total_documents": len(self.documents),
            "total_chunks": len(self.chunks),
            "total_tokens": self.total_tokens,
            "unique_terms": len(self.inverted_index),
            "avg_chunk_tokens": round(self.avg_doc_length, 1),
            "index_time_seconds": round(self.index_time, 3),
            "documents": {
                doc_id: {
                    "chunks": info["chunk_count"],
                    "format": info["metadata"].get("format", "unknown"),
                    "filename": info["metadata"].get("filename", "unknown"),
                }
                for doc_id, info in self.documents.items()
            },
        }

    def save(self, filepath: str) -> None:
        """Save index to a JSON file."""
        data = {
            "version": "1.0.0",
            "chunks": [
                {
                    "text": c["text"],
                    "tokens": c["tokens"],
                    "doc_id": c["doc_id"],
                    "index": c["index"],
                    "global_index": c["global_index"],
                    "metadata": c.get("metadata", {}),
                }
                for c in self.chunks
            ],
            "documents": self.documents,
            "stats": self.get_stats(),
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, filepath: str) -> Dict[str, Any]:
        """Load index from a JSON file and rebuild."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.chunks = data["chunks"]
        self.documents = data["documents"]
        return self.build_index()
