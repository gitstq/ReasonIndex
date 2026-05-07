"""
Document parsers for various file formats.

Supports: TXT, MD, JSON, CSV, HTML (basic), LOG, and source code files.
Each parser extracts raw text content and metadata from documents.
"""

import json
import csv
import re
import os
from typing import Dict, List, Optional, Any
from ..utils.text_utils import clean_text, extract_metadata


class BaseParser:
    """Base class for all document parsers."""

    supported_extensions: List[str] = []

    @classmethod
    def can_parse(cls, filepath: str) -> bool:
        """Check if this parser can handle the given file."""
        ext = os.path.splitext(filepath)[1].lower()
        return ext in cls.supported_extensions

    @classmethod
    def parse(cls, filepath: str) -> Dict[str, Any]:
        """Parse document and return content dict with 'text' and 'metadata'."""
        raise NotImplementedError


class TextParser(BaseParser):
    """Parser for plain text files (.txt, .log, .md)."""

    supported_extensions = [".txt", ".text", ".log", ".md", ".markdown", ".rst", ".cfg", ".ini", ".conf"]

    @classmethod
    def parse(cls, filepath: str) -> Dict[str, Any]:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        return {
            "text": clean_text(text),
            "metadata": extract_metadata(filepath, {
                "format": "text",
                "size": len(text),
                "lines": text.count("\n") + 1,
            })
        }


class MarkdownParser(BaseParser):
    """Parser for Markdown files with structure extraction."""

    supported_extensions = [".md", ".markdown"]

    @classmethod
    def parse(cls, filepath: str) -> Dict[str, Any]:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        headings = re.findall(r"^(#{1,6})\s+(.+)$", text, re.MULTILINE)
        heading_list = [f"{'#' * len(h[0])} {h[1]}" for h in headings]
        clean = re.sub(r"!\[.*?\]\(.*?\)", "", text)
        clean = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", clean)
        clean = re.sub(r"[#*`~>_|-]{2,}", "", clean)
        clean = re.sub(r"```[\s\S]*?```", "", clean)
        return {
            "text": clean_text(clean),
            "metadata": extract_metadata(filepath, {
                "format": "markdown",
                "headings": heading_list[:20],
                "heading_count": len(headings),
            })
        }


class JsonParser(BaseParser):
    """Parser for JSON files - extracts all string values recursively."""

    supported_extensions = [".json"]

    @classmethod
    def _extract_strings(cls, obj: Any, depth: int = 0, max_depth: int = 10) -> str:
        if depth > max_depth:
            return ""
        parts = []
        if isinstance(obj, str):
            parts.append(obj)
        elif isinstance(obj, dict):
            for key, value in obj.items():
                if isinstance(key, str):
                    parts.append(key)
                parts.append(cls._extract_strings(value, depth + 1, max_depth))
        elif isinstance(obj, list):
            for item in obj:
                parts.append(cls._extract_strings(item, depth + 1, max_depth))
        return " ".join(parts)

    @classmethod
    def parse(cls, filepath: str) -> Dict[str, Any]:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)
        text = cls._extract_strings(data)
        keys = list(data.keys()) if isinstance(data, dict) else []
        return {
            "text": clean_text(text),
            "metadata": extract_metadata(filepath, {
                "format": "json",
                "top_keys": keys[:20],
                "type": type(data).__name__,
            })
        }


class CsvParser(BaseParser):
    """Parser for CSV/TSV files - concatenates all cell values."""

    supported_extensions = [".csv", ".tsv"]

    @classmethod
    def parse(cls, filepath: str) -> Dict[str, Any]:
        ext = os.path.splitext(filepath)[1].lower()
        delimiter = "\t" if ext == ".tsv" else ","
        rows = []
        headers = []
        with open(filepath, "r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.reader(f, delimiter=delimiter)
            for i, row in enumerate(reader):
                if i == 0:
                    headers = row
                rows.append(" ".join(cell.strip() for cell in row if cell.strip()))
        text = " ".join(rows)
        return {
            "text": clean_text(text),
            "metadata": extract_metadata(filepath, {
                "format": "csv",
                "headers": headers,
                "row_count": len(rows),
                "column_count": len(headers),
            })
        }


class HtmlParser(BaseParser):
    """Basic HTML parser - strips tags and extracts text content."""

    supported_extensions = [".html", ".htm"]

    @classmethod
    def parse(cls, filepath: str) -> Dict[str, Any]:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            html = f.read()
        clean = re.sub(r"<script[\s\S]*?</script>", "", html, flags=re.IGNORECASE)
        clean = re.sub(r"<style[\s\S]*?</style>", "", clean, flags=re.IGNORECASE)
        clean = re.sub(r"<[^>]+>", " ", clean)
        entities = {
            "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"',
            "&#39;": "'", "&nbsp;": " ", "&mdash;": "—", "&ndash;": "–",
        }
        for entity, char in entities.items():
            clean = clean.replace(entity, char)
        title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
        title = title_match.group(1).strip() if title_match else ""
        return {
            "text": clean_text(clean),
            "metadata": extract_metadata(filepath, {
                "format": "html",
                "title": title,
            })
        }


class CodeParser(BaseParser):
    """Parser for source code files - extracts comments and identifiers."""

    supported_extensions = [
        ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".c", ".cpp", ".h", ".hpp",
        ".cs", ".go", ".rs", ".rb", ".php", ".swift", ".kt", ".scala", ".sh",
        ".bash", ".zsh", ".fish", ".ps1", ".bat", ".cmd", ".sql", ".r", ".lua",
        ".pl", ".ex", ".exs", ".erl", ".hrl", ".clj", ".cljs", ".hs", ".ml",
        ".vim", ".el", ".lisp", ".scm", ".tcl", ".m", ".mm",
    ]

    @classmethod
    def _extract_code_text(cls, filepath: str) -> str:
        ext = os.path.splitext(filepath)[1].lower()
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()

        parts = []
        in_block_comment = False
        line_comment_prefixes = {
            ".py": "#", ".sh": "#", ".bash": "#", ".zsh": "#", ".fish": "#",
            ".rb": "#", ".pl": "#", ".r": "#", ".lua": "--",
            ".vim": '"', ".el": ";", ".lisp": ";", ".scm": ";",
            ".hs": "--", ".ml": "(*", ".ex": "#", ".exs": "#",
            ".sql": "--",
            ".js": "//", ".ts": "//", ".jsx": "//", ".tsx": "//",
            ".java": "//", ".c": "//", ".cpp": "//", ".h": "//", ".hpp": "//",
            ".cs": "//", ".go": "//", ".rs": "//", ".swift": "//",
            ".kt": "//", ".scala": "//", ".php": "//",
        }
        comment_prefix = line_comment_prefixes.get(ext, "//")

        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            if "/*" in stripped and "*/" not in stripped:
                in_block_comment = True
                idx = stripped.find("/*")
                comment_text = stripped[idx + 2:]
                if comment_text.strip():
                    parts.append(comment_text.strip())
                continue
            if in_block_comment:
                if "*/" in stripped:
                    in_block_comment = False
                    idx = stripped.find("*/")
                    comment_text = stripped[:idx]
                    if comment_text.strip():
                        parts.append(comment_text.strip())
                else:
                    parts.append(stripped)
                continue
            if stripped.startswith(comment_prefix):
                comment_text = stripped[len(comment_prefix):].strip()
                if comment_text:
                    parts.append(comment_text)
            elif ext == ".py" and ('"""' in stripped or "'''" in stripped):
                parts.append(stripped.replace('"""', "").replace("'''", "").strip())

        identifier_patterns = [
            r"(?:class|def|async\s+def|function|func|fn|let|const|var|interface|type|struct|enum|trait|impl|module|package)\s+([A-Za-z_]\w*)",
        ]
        for pattern in identifier_patterns:
            matches = re.findall(pattern, " ".join(lines))
            parts.extend(matches)

        return " ".join(parts)

    @classmethod
    def parse(cls, filepath: str) -> Dict[str, Any]:
        text = cls._extract_code_text(filepath)
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            full_text = f.read()
        return {
            "text": clean_text(text) if text else clean_text(full_text[:2000]),
            "metadata": extract_metadata(filepath, {
                "format": "code",
                "language": os.path.splitext(filepath)[1].lower().lstrip("."),
                "lines": full_text.count("\n") + 1,
            })
        }


ALL_PARSERS: List[type] = [
    MarkdownParser,
    JsonParser,
    CsvParser,
    HtmlParser,
    CodeParser,
    TextParser,
]


def get_parser(filepath: str) -> Optional[BaseParser]:
    """Get the appropriate parser for a file."""
    for parser in ALL_PARSERS:
        if parser.can_parse(filepath):
            return parser
    return None


def parse_document(filepath: str) -> Dict[str, Any]:
    """Parse a document using the appropriate parser."""
    parser = get_parser(filepath)
    if parser is None:
        raise ValueError(
            f"Unsupported file format: {os.path.splitext(filepath)[1]}. "
            f"Supported: {', '.join(sorted(set(ext for p in ALL_PARSERS for ext in p.supported_extensions)))}"
        )
    return parser.parse(filepath)
