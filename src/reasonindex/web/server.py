"""Built-in web search UI for ReasonIndex.

Provides a lightweight HTTP server with a search interface,
powered entirely by Python's standard library.
"""

import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional
from urllib.parse import urlparse, parse_qs

from ..indexer.indexer import DocumentIndex
from ..search.engine import SearchEngine


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ReasonIndex - Document Search</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}
.container{max-width:900px;margin:0 auto;padding:20px}
.header{text-align:center;padding:40px 0 30px}
.header h1{font-size:2.2em;background:linear-gradient(135deg,#60a5fa,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:8px}
.header p{color:#94a3b8;font-size:1em}
.search-box{display:flex;gap:12px;margin-bottom:30px}
.search-box input{flex:1;padding:14px 20px;border-radius:12px;border:1px solid #334155;background:#1e293b;color:#e2e8f0;font-size:1em;outline:none;transition:border-color .2s}
.search-box input:focus{border-color:#60a5fa}
.search-box button{padding:14px 28px;border-radius:12px;border:none;background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:white;font-size:1em;cursor:pointer;transition:opacity .2s}
.search-box button:hover{opacity:.9}
.filters{display:flex;gap:10px;margin-bottom:20px;flex-wrap:wrap}
.filters select,.filters label{padding:8px 14px;border-radius:8px;border:1px solid #334155;background:#1e293b;color:#e2e8f0;font-size:.9em}
.stats{background:#1e293b;border-radius:12px;padding:16px 20px;margin-bottom:20px;display:flex;gap:24px;flex-wrap:wrap}
.stat-item{text-align:center}
.stat-item .value{font-size:1.5em;font-weight:700;color:#60a5fa}
.stat-item .label{font-size:.8em;color:#94a3b8;margin-top:2px}
.result{background:#1e293b;border-radius:12px;padding:20px;margin-bottom:12px;border:1px solid #334155;transition:border-color .2s}
.result:hover{border-color:#60a5fa}
.result-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.result-score{background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:white;padding:4px 12px;border-radius:20px;font-size:.85em;font-weight:600}
.result-meta{color:#94a3b8;font-size:.85em}
.result-text{line-height:1.7;color:#cbd5e1;font-size:.95em}
.result-text mark{background:#3b82f640;color:#60a5fa;border-radius:3px;padding:0 2px}
.result-footer{margin-top:10px;display:flex;gap:12px}
.tag{background:#334155;padding:3px 10px;border-radius:6px;font-size:.8em;color:#94a3b8}
.empty{text-align:center;padding:60px 20px;color:#64748b}
.empty .icon{font-size:3em;margin-bottom:16px}
.api-info{background:#1e293b;border-radius:12px;padding:20px;margin-top:30px;border:1px solid #334155}
.api-info h3{color:#60a5fa;margin-bottom:12px}
.api-info code{background:#0f172a;padding:2px 8px;border-radius:4px;font-size:.9em;color:#a78bfa}
.api-info pre{background:#0f172a;padding:16px;border-radius:8px;margin-top:10px;overflow-x:auto;font-size:.85em;color:#cbd5e1}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>ReasonIndex</h1>
<p>Lightweight Reasoning-based Document Search Engine</p>
</div>
<div class="search-box">
<input type="text" id="query" placeholder="Enter your search query..." autofocus>
<button onclick="doSearch()">Search</button>
</div>
<div class="filters">
<select id="method" onchange="doSearch()">
<option value="hybrid">Hybrid (TF-IDF + BM25)</option>
<option value="tfidf">TF-IDF</option>
<option value="bm25">BM25</option>
</select>
<select id="topk" onchange="doSearch()">
<option value="10">Top 10</option>
<option value="5">Top 5</option>
<option value="20">Top 20</option>
<option value="50">Top 50</option>
</select>
</div>
<div class="stats" id="stats"></div>
<div id="results"></div>
<div class="api-info">
<h3>API Endpoints</h3>
<p>GET <code>/api/search?q=query&method=hybrid&top_k=10</code> - Search API</p>
<p>GET <code>/api/stats</code> - Index Statistics</p>
<pre>curl "http://localhost:{port}/api/search?q=your+query&top_k=5"</pre>
</div>
</div>
<script>
const port = {port};
let currentQuery = '';

document.getElementById('query').addEventListener('keydown', e => {{
    if(e.key === 'Enter') doSearch();
}});

async function doSearch() {{
    const q = document.getElementById('query').value.trim();
    if(!q) return;
    currentQuery = q;
    const method = document.getElementById('method').value;
    const topk = document.getElementById('topk').value;
    const res = await fetch(`/api/search?q=${{encodeURIComponent(q)}}&method=${{method}}&top_k=${{topk}}`);
    const data = await res.json();
    renderResults(data, q);
}}

async function loadStats() {{
    const res = await fetch('/api/stats');
    const data = await res.json();
    const el = document.getElementById('stats');
    el.innerHTML = `
        <div class="stat-item"><div class="value">${{data.total_documents}}</div><div class="label">Documents</div></div>
        <div class="stat-item"><div class="value">${{data.total_chunks}}</div><div class="label">Chunks</div></div>
        <div class="stat-item"><div class="value">${{data.total_tokens.toLocaleString()}}</div><div class="label">Tokens</div></div>
        <div class="stat-item"><div class="value">${{data.unique_terms.toLocaleString()}}</div><div class="label">Unique Terms</div></div>
    `;
}}

function highlightText(text, query) {{
    if(!query) return text;
    const terms = query.toLowerCase().split(/\s+/).filter(t => t.length > 1);
    let result = text;
    terms.forEach(term => {{
        const regex = new RegExp(`(${{term.replace(/[.*+?^${{}}()|[\]\\]/g, '\\$&')}})`, 'gi');
        result = result.replace(regex, '<mark>$1</mark>');
    }});
    return result;
}}

function renderResults(data, query) {{
    const el = document.getElementById('results');
    if(!data.results || data.results.length === 0) {{
        el.innerHTML = `<div class="empty"><div class="icon">🔍</div><p>No results found for "<strong>${{query}}</strong>"</p></div>`;
        return;
    }}
    let html = `<p style="color:#94a3b8;margin-bottom:16px">Found ${{data.results.length}} result(s) for "<strong>${{query}}</strong>" (${{data.time_ms}}ms)</p>`;
    data.results.forEach((r, i) => {{
        const snippet = r.text.length > 300 ? r.text.substring(0, 300) + '...' : r.text;
        const highlighted = highlightText(snippet, query);
        html += `
        <div class="result">
            <div class="result-header">
                <div class="result-meta">#${{i+1}} | ${{r.metadata.filename || 'unknown'}} | Chunk ${{r.chunk_index}} | ${{r.token_count}} tokens</div>
                <div class="result-score">${{r.score.toFixed(4)}}</div>
            </div>
            <div class="result-text">${{highlighted}}</div>
            <div class="result-footer">
                <span class="tag">${{r.metadata.format || 'unknown'}}</span>
            </div>
        </div>`;
    }});
    el.innerHTML = html;
}}

loadStats();
</script>
</body>
</html>
"""


class SearchHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the search UI."""

    def __init__(self, search_engine: SearchEngine, *args, **kwargs):
        self.search_engine = search_engine
        super().__init__(*args, **kwargs)

    def log_message(self, format, *args):
        """Override to add custom logging."""
        sys.stderr.write(f"  [ReasonIndex] {args[0]}\n")

    def do_GET(self):
        """Handle GET requests."""
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            self._serve_html()
        elif path == "/api/search":
            self._handle_search(params)
        elif path == "/api/stats":
            self._handle_stats()
        else:
            self._send_json({"error": "Not found"}, 404)

    def _serve_html(self):
        """Serve the search UI HTML page."""
        port = self.server.server_address[1]
        html = HTML_TEMPLATE.replace("{port}", str(port))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def _handle_search(self, params):
        """Handle search API requests."""
        import time
        query = params.get("q", [""])[0]
        method = params.get("method", ["hybrid"])[0]
        top_k = int(params.get("top_k", ["10"])[0])

        if not query:
            self._send_json({"error": "Missing query parameter 'q'", "results": []})
            return

        start = time.time()
        results = self.search_engine.search(query, top_k=top_k, method=method)
        elapsed = (time.time() - start) * 1000

        self._send_json({
            "query": query,
            "method": method,
            "results": results,
            "total": len(results),
            "time_ms": round(elapsed, 2),
        })

    def _handle_stats(self):
        """Handle stats API requests."""
        stats = self.search_engine.index.get_stats()
        self._send_json(stats)

    def _send_json(self, data, status=200):
        """Send a JSON response."""
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))


def create_handler(search_engine: SearchEngine):
    """Create a handler class with the search engine bound."""
    def handler(*args, **kwargs):
        return SearchHandler(search_engine, *args, **kwargs)
    return handler


def start_web_ui(index: DocumentIndex, host: str = "127.0.0.1", port: int = 8765):
    """Start the web search UI server.

    Args:
        index: Built DocumentIndex to search.
        host: Host address to bind to.
        port: Port number to listen on.
    """
    engine = SearchEngine(index)
    handler = create_handler(engine)
    server = HTTPServer((host, port), handler)

    print(f"\n  🌐 ReasonIndex Web UI")
    print(f"  ─────────────────────────────")
    print(f"  Local:   http://{host}:{port}")
    print(f"  API:     http://{host}:{port}/api/search?q=test")
    print(f"  Stats:   http://{host}:{port}/api/stats")
    print(f"  Press Ctrl+C to stop\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Web server stopped.")
        server.server_close()
