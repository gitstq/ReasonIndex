"""Text utility functions for cleaning and processing text."""

import os
import re
import math
import time
from typing import Dict, Any, List, Tuple


def clean_text(text: str) -> str:
    """Clean and normalize text content."""
    if not text:
        return ""
    # Replace various whitespace with single space
    text = re.sub(r"[\t\r]+", " ", text)
    # Normalize multiple spaces
    text = re.sub(r" {2,}", " ", text)
    # Remove control characters except newline
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    # Normalize line breaks
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Collapse multiple newlines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_metadata(filepath: str, extra: Dict[str, Any] = None) -> Dict[str, Any]:
    """Extract basic file metadata."""
    stat = os.stat(filepath)
    metadata = {
        "filename": os.path.basename(filepath),
        "filepath": filepath,
        "size_bytes": stat.st_size,
        "modified_time": stat.st_mtime,
    }
    if extra:
        metadata.update(extra)
    return metadata


def tokenize(text: str) -> List[str]:
    """Simple whitespace + punctuation tokenizer with lowercasing."""
    text = text.lower()
    # Split on non-alphanumeric characters, keep words
    tokens = re.findall(r"[a-z0-9\u4e00-\u9fff]+", text)
    return tokens


def compute_tf(tokens: List[str]) -> Dict[str, float]:
    """Compute term frequency for a list of tokens."""
    if not tokens:
        return {}
    tf = {}
    for token in tokens:
        tf[token] = tf.get(token, 0) + 1
    # Normalize by total tokens
    total = len(tokens)
    return {k: v / total for k, v in tf.items()}


def compute_idf(documents: List[List[str]]) -> Dict[str, float]:
    """Compute inverse document frequency across multiple documents."""
    if not documents:
        return {}
    n = len(documents)
    df = {}
    for doc_tokens in documents:
        seen = set(doc_tokens)
        for token in seen:
            df[token] = df.get(token, 0) + 1
    # IDF with smoothing
    return {
        token: math.log((n + 1) / (freq + 1)) + 1
        for token, freq in df.items()
    }


def compute_bm25_score(
    query_tokens: List[str],
    doc_tokens: List[str],
    idf: Dict[str, float],
    avg_dl: float,
    k1: float = 1.5,
    b: float = 0.75,
) -> float:
    """Compute BM25 score for a document against a query."""
    if not doc_tokens:
        return 0.0
    dl = len(doc_tokens)
    tf = {}
    for token in doc_tokens:
        tf[token] = tf.get(token, 0) + 1

    score = 0.0
    for qt in query_tokens:
        if qt not in tf:
            continue
        term_tf = tf[qt]
        term_idf = idf.get(qt, 0)
        numerator = term_tf * (k1 + 1)
        denominator = term_tf + k1 * (1 - b + b * (dl / avg_dl))
        score += term_idf * (numerator / denominator)
    return score


def jaccard_similarity(set_a: set, set_b: set) -> float:
    """Compute Jaccard similarity between two sets."""
    if not set_a and not set_b:
        return 0.0
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union > 0 else 0.0


def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def format_time(timestamp: float) -> str:
    """Format Unix timestamp to readable string."""
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(timestamp))


def truncate_text(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """Truncate text to max length with suffix."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def highlight_matches(text: str, query: str, prefix: str = "\033[1;33m", suffix: str = "\033[0m") -> str:
    """Highlight query terms in text with ANSI color codes."""
    if not query:
        return text
    terms = tokenize(query)
    for term in terms:
        pattern = re.compile(re.escape(term), re.IGNORECASE)
        text = pattern.sub(f"{prefix}\\g<0>{suffix}", text)
    return text
