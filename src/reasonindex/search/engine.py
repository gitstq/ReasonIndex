"""Search module - provides search interfaces."""

from typing import List, Dict, Any, Optional
from ..indexer.indexer import DocumentIndex
from ..utils.text_utils import truncate_text, highlight_matches


class SearchEngine:
    """High-level search interface with formatting and filtering."""

    def __init__(self, index: DocumentIndex):
        """Initialize search engine with a document index.

        Args:
            index: Built DocumentIndex to search against.
        """
        self.index = index

    def search(
        self,
        query: str,
        top_k: int = 10,
        method: str = "hybrid",
        min_score: float = 0.0,
        doc_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Search with filtering and formatting.

        Args:
            query: Search query.
            top_k: Max results to return.
            method: Search method (tfidf, bm25, hybrid).
            min_score: Minimum score threshold.
            doc_filter: Optional doc_id to filter results.

        Returns:
            List of formatted search results.
        """
        results = self.index.search(query, top_k=top_k * 2, method=method)

        # Apply filters
        if doc_filter:
            results = [r for r in results if r["doc_id"] == doc_filter]
        if min_score > 0:
            results = [r for r in results if r["score"] >= min_score]

        return results[:top_k]

    def format_results(
        self,
        results: List[Dict[str, Any]],
        query: str = "",
        show_snippets: bool = True,
        max_snippet_length: int = 300,
        colorize: bool = True,
    ) -> str:
        """Format search results as readable text.

        Args:
            results: Search results to format.
            query: Original query for highlighting.
            show_snippets: Whether to show text snippets.
            max_snippet_length: Max length of text snippets.
            colorize: Whether to use ANSI color highlighting.

        Returns:
            Formatted string of results.
        """
        if not results:
            return "  No results found."

        lines = []
        lines.append(f"  Found {len(results)} result(s):\n")

        for i, result in enumerate(results, 1):
            score_bar = self._score_bar(result["score"])
            filename = result["metadata"].get("filename", "unknown")
            doc_format = result["metadata"].get("format", "unknown")

            lines.append(f"  [{i}] Score: {result['score']:.4f} {score_bar}")
            lines.append(f"      File: {filename} (chunk #{result['chunk_index']}, {result['token_count']} tokens)")

            if show_snippets:
                snippet = result["text"]
                if colorize and query:
                    snippet = highlight_matches(snippet, query)
                else:
                    snippet = truncate_text(snippet, max_snippet_length)
                lines.append(f"      Text: {snippet}")

            lines.append("")

        return "\n".join(lines)

    def _score_bar(self, score: float, max_width: int = 20) -> str:
        """Create a visual score bar."""
        normalized = min(score / 2.0, 1.0)  # Normalize to 0-1
        filled = int(normalized * max_width)
        empty = max_width - filled
        return f"[{'█' * filled}{'░' * empty}]"

    def interactive_search(self) -> None:
        """Run an interactive search session in the terminal."""
        import readline

        print("\n" + "=" * 60)
        print("  ReasonIndex Interactive Search")
        print(f"  Indexed: {self.index.total_chunks} chunks from {self.index.total_documents} documents")
        print("  Type 'quit' or 'exit' to stop, 'stats' for index info")
        print("=" * 60 + "\n")

        while True:
            try:
                query = input("🔍 Search > ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break

            if not query:
                continue
            if query.lower() in ("quit", "exit", "q"):
                print("Goodbye!")
                break
            if query.lower() == "stats":
                self._print_stats()
                continue
            if query.lower() == "help":
                self._print_help()
                continue
            if query.startswith("method "):
                parts = query.split(maxsplit=1)
                if len(parts) > 1 and parts[1] in ("tfidf", "bm25", "hybrid"):
                    print(f"  Search method set to: {parts[1]}")
                    self._current_method = parts[1]
                else:
                    print("  Usage: method <tfidf|bm25|hybrid>")
                continue

            method = getattr(self, "_current_method", "hybrid")
            results = self.search(query, top_k=5, method=method)
            print(self.format_results(results, query))

    def _print_stats(self) -> None:
        """Print index statistics."""
        stats = self.index.get_stats()
        print(f"\n  📊 Index Statistics:")
        print(f"     Documents:  {stats['total_documents']}")
        print(f"     Chunks:     {stats['total_chunks']}")
        print(f"     Tokens:     {stats['total_tokens']:,}")
        print(f"     Unique:     {stats['unique_terms']:,}")
        print(f"     Avg/Chunk:  {stats['avg_chunk_tokens']}")
        print(f"     Build Time: {stats['index_time_seconds']}s\n")

    def _print_help(self) -> None:
        """Print help information."""
        print("""
  📖 Available Commands:
     <query>       - Search the index
     stats         - Show index statistics
     method <name> - Set search method (tfidf, bm25, hybrid)
     help          - Show this help
     quit/exit     - Exit search
""")
