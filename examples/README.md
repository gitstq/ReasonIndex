# Example: Getting Started with ReasonIndex

This example demonstrates how to use ReasonIndex to index and search documents.

## Step 1: Create some sample documents

The `examples/docs/` directory contains sample documents in various formats.

## Step 2: Index the documents

```bash
cd ReasonIndex
python -m reasonindex.cli index ./examples/docs -o docs.idx
```

## Step 3: Search the index

```bash
# Basic search
python -m reasonindex.cli search "machine learning" -i docs.idx

# Interactive mode
python -m reasonindex.cli interactive -i docs.idx

# Web UI
python -m reasonindex.cli web -i docs.idx --port 8080
```

## Step 4: Use as a Python library

```python
from reasonindex.indexer.indexer import DocumentIndex
from reasonindex.search.engine import SearchEngine

# Create and build index
index = DocumentIndex()
index.add_directory("./examples/docs")
index.build_index()

# Search
engine = SearchEngine(index)
results = engine.search("your query", top_k=5)
for r in results:
    print(f"[{r['score']:.4f}] {r['text'][:100]}...")
```
