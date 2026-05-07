#!/usr/bin/env python3
"""
ReasonIndex CLI - Lightweight Reasoning-based Document Index & Intelligent Search Engine

Usage:
    reasonindex index <path>          Index files/directories
    reasonindex search <query>        Search the index
    reasonindex interactive           Interactive search mode
    reasonindex web                   Start web search UI
    reasonindex stats                 Show index statistics
    reasonindex serve <index.json>    Load and search a saved index
"""

import sys
import os
import argparse
import json
import time

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from reasonindex.indexer.indexer import DocumentIndex
from reasonindex.search.engine import SearchEngine
from reasonindex.web.server import start_web_ui
from reasonindex import __version__


def cmd_index(args):
    """Index files or directories."""
    index = DocumentIndex(
        chunk_strategy=args.strategy,
        chunk_size=args.chunk_size,
        chunk_overlap=args.overlap,
    )

    target = args.path
    if os.path.isfile(target):
        print(f"\n  📄 Indexing file: {target}")
        try:
            chunks = index.add_file(target)
            print(f"  ✅ Indexed: {chunks} chunk(s)")
        except ValueError as e:
            print(f"  ❌ Error: {e}")
            return 1
    elif os.path.isdir(target):
        print(f"\n  📁 Indexing directory: {target}")
        files, chunks, errors = index.add_directory(
            target,
            recursive=not args.no_recursive,
            extensions=args.extensions.split(",") if args.extensions else None,
        )
        print(f"  ✅ Indexed: {files} file(s), {chunks} chunk(s)")
        if errors:
            print(f"  ⚠️  Errors: {len(errors)}")
            for err in errors[:5]:
                print(f"     - {err}")
    else:
        print(f"  ❌ Path not found: {target}")
        return 1

    # Build the index
    print("\n  🔨 Building index...")
    stats = index.build_index()
    print(f"  ✅ Index built in {stats['index_time_seconds']}s")
    print(f"     Documents: {stats['total_documents']}")
    print(f"     Chunks:    {stats['total_chunks']}")
    print(f"     Tokens:    {stats['total_tokens']:,}")
    print(f"     Unique:    {stats['unique_terms']:,}")

    # Save index if output specified
    if args.output:
        index.save(args.output)
        size = os.path.getsize(args.output)
        print(f"\n  💾 Index saved to: {args.output} ({size:,} bytes)")

    # Auto-search if query provided
    if args.query:
        print(f"\n  🔍 Searching for: {args.query}")
        engine = SearchEngine(index)
        results = engine.search(args.query, top_k=args.top_k, method=args.method)
        print(engine.format_results(results, args.query))

    return 0


def cmd_search(args):
    """Search the index."""
    if not args.index_file or not os.path.exists(args.index_file):
        print("  ❌ Index file not found. Use 'reasonindex index' first or specify --index.")
        return 1

    index = DocumentIndex()
    print(f"  📂 Loading index: {args.index_file}")
    index.load(args.index_file)
    stats = index.get_stats()
    print(f"  ✅ Loaded: {stats['total_chunks']} chunks from {stats['total_documents']} documents\n")

    engine = SearchEngine(index)
    results = engine.search(args.query, top_k=args.top_k, method=args.method)
    print(engine.format_results(results, args.query))
    return 0


def cmd_interactive(args):
    """Interactive search mode."""
    if not args.index_file or not os.path.exists(args.index_file):
        print("  ❌ Index file not found. Use 'reasonindex index' first or specify --index.")
        return 1

    index = DocumentIndex()
    index.load(args.index_file)
    engine = SearchEngine(index)
    engine.interactive_search()
    return 0


def cmd_web(args):
    """Start web search UI."""
    if not args.index_file or not os.path.exists(args.index_file):
        print("  ❌ Index file not found. Use 'reasonindex index' first or specify --index.")
        return 1

    index = DocumentIndex()
    print(f"  📂 Loading index: {args.index_file}")
    index.load(args.index_file)
    stats = index.get_stats()
    print(f"  ✅ Loaded: {stats['total_chunks']} chunks from {stats['total_documents']} documents")

    start_web_ui(index, host=args.host, port=args.port)
    return 0


def cmd_stats(args):
    """Show index statistics."""
    if not args.index_file or not os.path.exists(args.index_file):
        print("  ❌ Index file not found. Use 'reasonindex index' first or specify --index.")
        return 1

    index = DocumentIndex()
    index.load(args.index_file)
    stats = index.get_stats()

    print(f"\n  📊 ReasonIndex Statistics")
    print(f"  ─────────────────────────────")
    print(f"  Documents:      {stats['total_documents']}")
    print(f"  Total Chunks:   {stats['total_chunks']}")
    print(f"  Total Tokens:   {stats['total_tokens']:,}")
    print(f"  Unique Terms:   {stats['unique_terms']:,}")
    print(f"  Avg Tokens/Chk: {stats['avg_chunk_tokens']}")
    print(f"  Index Build:    {stats['index_time_seconds']}s")

    if stats.get("documents"):
        print(f"\n  📄 Document Details:")
        for doc_id, info in stats["documents"].items():
            print(f"     [{info['format']:8s}] {info['chunks']:3d} chunks | {info['filename']}")
    print()
    return 0


def cmd_serve(args):
    """Load a saved index and start web UI."""
    if not os.path.exists(args.index_file):
        print(f"  ❌ Index file not found: {args.index_file}")
        return 1

    index = DocumentIndex()
    index.load(args.index_file)
    stats = index.get_stats()
    print(f"  ✅ Loaded: {stats['total_chunks']} chunks from {stats['total_documents']} documents")

    start_web_ui(index, host=args.host, port=args.port)
    return 0


def main():
    parser = argparse.ArgumentParser(
        prog="reasonindex",
        description="ReasonIndex - Lightweight Reasoning-based Document Index & Intelligent Search Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  reasonindex index ./docs -o docs.idx
  reasonindex index ./docs --query "machine learning"
  reasonindex search "how does it work" -i docs.idx
  reasonindex interactive -i docs.idx
  reasonindex web -i docs.idx --port 8080
  reasonindex stats -i docs.idx
        """,
    )
    parser.add_argument("-v", "--version", action="version", version=f"ReasonIndex v{__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Index command
    p_index = subparsers.add_parser("index", help="Index files or directories")
    p_index.add_argument("path", help="File or directory path to index")
    p_index.add_argument("-o", "--output", help="Save index to file")
    p_index.add_argument("--strategy", default="semantic", choices=["paragraph", "sentence", "fixed", "semantic"], help="Chunking strategy (default: semantic)")
    p_index.add_argument("--chunk-size", type=int, default=512, help="Max tokens per chunk (default: 512)")
    p_index.add_argument("--overlap", type=int, default=64, help="Chunk overlap tokens (default: 64)")
    p_index.add_argument("--no-recursive", action="store_true", help="Don't search subdirectories")
    p_index.add_argument("--extensions", help="Comma-separated file extensions to include")
    p_index.add_argument("--query", help="Search query after indexing")
    p_index.add_argument("--top-k", type=int, default=10, help="Number of search results (default: 10)")
    p_index.add_argument("--method", default="hybrid", choices=["tfidf", "bm25", "hybrid"], help="Search method (default: hybrid)")

    # Search command
    p_search = subparsers.add_parser("search", help="Search the index")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("-i", "--index-file", default="reasonindex.idx", help="Index file path")
    p_search.add_argument("--top-k", type=int, default=10, help="Number of results")
    p_search.add_argument("--method", default="hybrid", choices=["tfidf", "bm25", "hybrid"], help="Search method")

    # Interactive command
    p_interactive = subparsers.add_parser("interactive", aliases=["repl"], help="Interactive search mode")
    p_interactive.add_argument("-i", "--index-file", default="reasonindex.idx", help="Index file path")

    # Web command
    p_web = subparsers.add_parser("web", help="Start web search UI")
    p_web.add_argument("-i", "--index-file", default="reasonindex.idx", help="Index file path")
    p_web.add_argument("--host", default="127.0.0.1", help="Host address")
    p_web.add_argument("--port", type=int, default=8765, help="Port number")

    # Stats command
    p_stats = subparsers.add_parser("stats", help="Show index statistics")
    p_stats.add_argument("-i", "--index-file", default="reasonindex.idx", help="Index file path")

    # Serve command
    p_serve = subparsers.add_parser("serve", help="Load index and start web UI")
    p_serve.add_argument("index_file", help="Index file path")
    p_serve.add_argument("--host", default="127.0.0.1", help="Host address")
    p_serve.add_argument("--port", type=int, default=8765, help="Port number")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    commands = {
        "index": cmd_index,
        "search": cmd_search,
        "interactive": cmd_interactive,
        "repl": cmd_interactive,
        "web": cmd_web,
        "stats": cmd_stats,
        "serve": cmd_serve,
    }

    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
