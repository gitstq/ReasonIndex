"""Document chunking module for splitting documents into indexable segments."""

import re
from typing import List, Dict, Any, Optional
from ..utils.text_utils import clean_text, tokenize


class TextChunker:
    """Split documents into overlapping chunks for indexing.

    Supports multiple splitting strategies:
    - paragraph: Split on double newlines
    - sentence: Split on sentence boundaries
    - fixed: Split on fixed token count
    - semantic: Split on section headings + paragraph boundaries
    """

    def __init__(
        self,
        strategy: str = "semantic",
        chunk_size: int = 512,
        chunk_overlap: int = 64,
        min_chunk_size: int = 50,
    ):
        """Initialize chunker.

        Args:
            strategy: Splitting strategy (paragraph, sentence, fixed, semantic).
            chunk_size: Maximum tokens per chunk.
            chunk_overlap: Number of overlapping tokens between chunks.
            min_chunk_size: Minimum tokens per chunk (smaller chunks are merged).
        """
        self.strategy = strategy
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size

    def chunk(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Split text into chunks.

        Args:
            text: Input text to chunk.
            metadata: Optional metadata to attach to each chunk.

        Returns:
            List of chunk dicts with 'text', 'tokens', 'index', and 'metadata'.
        """
        if not text or not text.strip():
            return []

        text = clean_text(text)
        metadata = metadata or {}

        if self.strategy == "paragraph":
            segments = self._split_paragraphs(text)
        elif self.strategy == "sentence":
            segments = self._split_sentences(text)
        elif self.strategy == "fixed":
            segments = self._split_fixed(text)
        elif self.strategy == "semantic":
            segments = self._split_semantic(text)
        else:
            segments = self._split_paragraphs(text)

        # Build chunks with overlap
        chunks = self._build_chunks(segments, metadata)
        return chunks

    def _split_paragraphs(self, text: str) -> List[str]:
        """Split text on paragraph boundaries."""
        paragraphs = re.split(r"\n\s*\n", text)
        return [p.strip() for p in paragraphs if p.strip()]

    def _split_sentences(self, text: str) -> List[str]:
        """Split text on sentence boundaries."""
        # Split on common sentence terminators
        sentences = re.split(r'(?<=[.!?。！？\n])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _split_fixed(self, text: str) -> List[str]:
        """Split text into fixed-size token chunks."""
        tokens = tokenize(text)
        segments = []
        for i in range(0, len(tokens), self.chunk_size):
            chunk_tokens = tokens[i:i + self.chunk_size]
            segments.append(" ".join(chunk_tokens))
        return segments

    def _split_semantic(self, text: str) -> List[str]:
        """Split text using semantic boundaries (headings + paragraphs)."""
        segments = []

        # First, try to split on markdown headings
        heading_pattern = r"^(#{1,6}\s+.+)$"
        lines = text.split("\n")
        current_section = []

        for line in lines:
            if re.match(heading_pattern, line.strip()):
                # Save current section
                if current_section:
                    section_text = "\n".join(current_section).strip()
                    if section_text:
                        segments.append(section_text)
                    current_section = []
                current_section.append(line)
            else:
                current_section.append(line)

        if current_section:
            section_text = "\n".join(current_section).strip()
            if section_text:
                segments.append(section_text)

        # If no headings found, fall back to paragraph splitting
        if len(segments) <= 1:
            segments = self._split_paragraphs(text)

        return segments

    def _build_chunks(
        self, segments: List[str], metadata: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Build overlapping chunks from segments."""
        chunks = []
        chunk_index = 0

        for segment in segments:
            tokens = tokenize(segment)
            if not tokens:
                continue

            # If segment fits in one chunk
            if len(tokens) <= self.chunk_size:
                chunk_meta = {**metadata, "chunk_index": chunk_index, "token_count": len(tokens)}
                chunks.append({
                    "text": segment,
                    "tokens": tokens,
                    "index": chunk_index,
                    "metadata": chunk_meta,
                })
                chunk_index += 1
            else:
                # Split large segments with overlap
                for i in range(0, len(tokens), self.chunk_size - self.chunk_overlap):
                    chunk_tokens = tokens[i:i + self.chunk_size]
                    chunk_text = " ".join(chunk_tokens)
                    chunk_meta = {
                        **metadata,
                        "chunk_index": chunk_index,
                        "token_count": len(chunk_tokens),
                    }
                    chunks.append({
                        "text": chunk_text,
                        "tokens": chunk_tokens,
                        "index": chunk_index,
                        "metadata": chunk_meta,
                    })
                    chunk_index += 1
                    # Stop if we've reached the end
                    if i + self.chunk_size >= len(tokens):
                        break

        # Merge small chunks with neighbors
        if self.min_chunk_size > 0:
            chunks = self._merge_small_chunks(chunks)

        return chunks

    def _merge_small_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """Merge chunks that are too small with their neighbors."""
        if not chunks:
            return chunks

        merged = []
        i = 0
        while i < len(chunks):
            chunk = chunks[i]
            if len(chunk["tokens"]) < self.min_chunk_size and i + 1 < len(chunks):
                # Merge with next chunk
                next_chunk = chunks[i + 1]
                merged_tokens = chunk["tokens"] + next_chunk["tokens"]
                merged_text = chunk["text"] + " " + next_chunk["text"]
                merged.append({
                    "text": merged_text,
                    "tokens": merged_tokens,
                    "index": chunk["index"],
                    "metadata": {
                        **chunk["metadata"],
                        "token_count": len(merged_tokens),
                        "merged": True,
                    },
                })
                i += 2
            else:
                merged.append(chunk)
                i += 1

        return merged
