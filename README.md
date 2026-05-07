# 🔍 ReasonIndex

> **Lightweight Reasoning-based Document Index & Intelligent Search Engine**
> 轻量级推理式文档索引与智能检索引擎
> 輕量級推理式文檔索引與智能檢索引擎

[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)]()
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

---

**[English](#english)** | **[简体中文](#简体中文)** | **[繁體中文](#繁體中文)**

---

<a id="english"></a>

## 🎉 Introduction

**ReasonIndex** is a lightweight, zero-dependency Python CLI tool for document indexing and intelligent retrieval. Inspired by the latest advancements in reasoning-based RAG (Retrieval-Augmented Generation), it implements a **hybrid TF-IDF + BM25 scoring engine** with query coverage analysis — all built entirely on Python's standard library.

### 💡 Why ReasonIndex?

- **Zero external dependencies** — runs anywhere Python 3.8+ is installed
- **Multi-format support** — TXT, Markdown, JSON, CSV, HTML, and 30+ source code languages
- **Hybrid scoring** — combines TF-IDF, BM25, and query coverage for intelligent ranking
- **Built-in Web UI** — instant search interface with REST API, no frontend build required
- **Interactive TUI** — terminal-based search with real-time scoring visualization

### 🌟 Key Differentiators

Unlike vector-based RAG solutions that require GPU and embedding models, ReasonIndex uses **pure algorithmic reasoning** to deliver fast, accurate search results with minimal resource usage. Perfect for local-first workflows, offline environments, and privacy-sensitive applications.

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 📄 **Multi-format Parsing** | TXT, MD, JSON, CSV, HTML, and 30+ programming languages |
| 🔪 **Smart Chunking** | 4 strategies: semantic, paragraph, sentence, fixed-size with overlap |
| 🧮 **TF-IDF Scoring** | Classic term frequency-inverse document frequency ranking |
| 📊 **BM25 Ranking** | Okapi BM25 with tunable k1 and b parameters |
| 🧠 **Hybrid Reasoning** | Combined scoring: 40% TF-IDF + 40% BM25 + 20% query coverage |
| 🌐 **Web Search UI** | Built-in dark-themed search interface with REST API |
| 💻 **Interactive TUI** | Terminal search with score bars, highlighting, and stats |
| 💾 **Index Persistence** | Save/load indexes as JSON for instant re-use |
| 📁 **Directory Scanning** | Recursive directory indexing with extension filtering |
| 🚀 **Zero Dependencies** | Pure Python standard library, no pip install needed |

---

## 🚀 Quick Start

### Installation

No installation required! Just clone and run:

```bash
git clone https://github.com/gitstq/ReasonIndex.git
cd ReasonIndex
```

### Index Documents

```bash
# Index a directory and save the index
PYTHONPATH=src python src/reasonindex/cli.py index ./docs -o my_index.idx

# Index with immediate search
PYTHONPATH=src python src/reasonindex/cli.py index ./docs -o my_index.idx --query "machine learning"

# Index with custom chunking
PYTHONPATH=src python src/reasonindex/cli.py index ./docs --strategy semantic --chunk-size 256 --overlap 32
```

### Search

```bash
# Quick search
PYTHONPATH=src python src/reasonindex/cli.py search "your query" -i my_index.idx

# Search with BM25 method
PYTHONPATH=src python src/reasonindex/cli.py search "database optimization" -i my_index.idx --method bm25

# Interactive search mode
PYTHONPATH=src python src/reasonindex/cli.py interactive -i my_index.idx
```

### Web UI

```bash
# Start web search interface
PYTHONPATH=src python src/reasonindex/cli.py web -i my_index.idx --port 8080
# Open http://127.0.0.1:8080 in your browser
```

### REST API

```bash
# Search API
curl "http://127.0.0.1:8080/api/search?q=machine+learning&method=hybrid&top_k=5"

# Stats API
curl "http://127.0.0.1:8080/api/stats"
```

---

## 📖 Usage Guide

### CLI Commands

| Command | Description |
|---------|-------------|
| `index <path>` | Index files or directories |
| `search <query>` | Search the index |
| `interactive` | Interactive search REPL |
| `web` | Start web search UI |
| `stats` | Show index statistics |
| `serve <index>` | Load index and start web UI |

### Python API

```python
from reasonindex.indexer.indexer import DocumentIndex
from reasonindex.search.engine import SearchEngine

# Create and build index
index = DocumentIndex(chunk_strategy="semantic", chunk_size=512)
index.add_directory("./my_documents")
index.build_index()

# Save for later
index.save("my_index.idx")

# Search
engine = SearchEngine(index)
results = engine.search("artificial intelligence", top_k=5, method="hybrid")

for r in results:
    print(f"[{r['score']:.4f}] {r['metadata']['filename']}")
    print(f"  {r['text'][:200]}...\n")
```

### Chunking Strategies

| Strategy | Best For |
|----------|----------|
| `semantic` | Markdown/docs with headings (default) |
| `paragraph` | Articles, essays, documentation |
| `sentence` | Conversational data, Q&A |
| `fixed` | Uniform chunking, code files |

### Search Methods

| Method | Description |
|--------|-------------|
| `hybrid` | TF-IDF + BM25 + coverage (recommended) |
| `tfidf` | Classic TF-IDF scoring |
| `bm25` | Okapi BM25 ranking |

---

## 💡 Design Philosophy & Roadmap

### Design Principles
- **Local-first**: All processing happens locally, no cloud dependencies
- **Zero-dependency**: Works with any Python 3.8+ installation
- **Extensible**: Clean architecture for adding new parsers and scoring methods
- **Privacy-respecting**: No data leaves your machine

### Roadmap
- [ ] Fuzzy matching support
- [ ] PDF parser (using stdlib only)
- [ ] Incremental index updates
- [ ] Query suggestion/autocomplete
- [ ] Export results to JSON/CSV
- [ ] Docker support

---

## 📦 Project Structure

```
ReasonIndex/
├── src/reasonindex/
│   ├── __init__.py          # Package metadata
│   ├── cli.py               # CLI entry point
│   ├── parsers/             # Document parsers
│   │   └── __init__.py      # TXT, MD, JSON, CSV, HTML, Code parsers
│   ├── indexer/             # Indexing engine
│   │   ├── chunker.py       # Text chunking strategies
│   │   └── indexer.py       # Document index with TF-IDF/BM25
│   ├── search/              # Search interface
│   │   └── engine.py        # Search engine with formatting
│   ├── web/                 # Web UI
│   │   └── server.py        # HTTP server with search API
│   └── utils/               # Utilities
│       └── text_utils.py    # Text processing functions
├── tests/                   # Unit tests (37 tests)
├── examples/                # Example documents & usage
├── setup.py                 # Package configuration
├── pyproject.toml           # Build system config
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Commit Convention
Follow [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions/changes

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

<a id="简体中文"></a>

## 🎉 项目介绍

**ReasonIndex** 是一款轻量级、零依赖的 Python CLI 文档索引与智能检索工具。灵感来源于最新的推理式 RAG（检索增强生成）技术，它实现了**混合 TF-IDF + BM25 评分引擎**，并融合查询覆盖率分析——完全基于 Python 标准库构建。

### 💡 为什么选择 ReasonIndex？

- **零外部依赖** — 只需 Python 3.8+ 即可运行，无需 pip install
- **多格式支持** — TXT、Markdown、JSON、CSV、HTML 及 30+ 种编程语言
- **混合评分** — 结合 TF-IDF、BM25 和查询覆盖率进行智能排序
- **内置 Web UI** — 即开即用的搜索界面 + REST API，无需前端构建
- **交互式 TUI** — 终端搜索，实时评分可视化

### 🌟 核心差异化

与需要 GPU 和嵌入模型的向量 RAG 方案不同，ReasonIndex 使用**纯算法推理**，以最少的资源消耗提供快速、准确的搜索结果。非常适合本地优先工作流、离线环境和隐私敏感场景。

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📄 **多格式解析** | TXT、MD、JSON、CSV、HTML 及 30+ 种编程语言 |
| 🔪 **智能分块** | 4 种策略：语义、段落、句子、固定大小（支持重叠） |
| 🧮 **TF-IDF 评分** | 经典词频-逆文档频率排序 |
| 📊 **BM25 排序** | Okapi BM25，可调 k1 和 b 参数 |
| 🧠 **混合推理** | 组合评分：40% TF-IDF + 40% BM25 + 20% 查询覆盖率 |
| 🌐 **Web 搜索界面** | 内置暗色主题搜索界面 + REST API |
| 💻 **交互式 TUI** | 终端搜索，带评分条、高亮和统计 |
| 💾 **索引持久化** | JSON 格式保存/加载索引，即开即用 |
| 📁 **目录扫描** | 递归目录索引，支持扩展名过滤 |
| 🚀 **零依赖** | 纯 Python 标准库，无需安装任何第三方包 |

---

## 🚀 快速开始

### 安装

无需安装！克隆即可运行：

```bash
git clone https://github.com/gitstq/ReasonIndex.git
cd ReasonIndex
```

### 索引文档

```bash
# 索引目录并保存索引
PYTHONPATH=src python src/reasonindex/cli.py index ./docs -o my_index.idx

# 索引后立即搜索
PYTHONPATH=src python src/reasonindex/cli.py index ./docs -o my_index.idx --query "机器学习"

# 自定义分块参数
PYTHONPATH=src python src/reasonindex/cli.py index ./docs --strategy semantic --chunk-size 256 --overlap 32
```

### 搜索

```bash
# 快速搜索
PYTHONPATH=src python src/reasonindex/cli.py search "你的查询" -i my_index.idx

# 使用 BM25 方法搜索
PYTHONPATH=src python src/reasonindex/cli.py search "数据库优化" -i my_index.idx --method bm25

# 交互式搜索模式
PYTHONPATH=src python src/reasonindex/cli.py interactive -i my_index.idx
```

### Web 界面

```bash
# 启动 Web 搜索界面
PYTHONPATH=src python src/reasonindex/cli.py web -i my_index.idx --port 8080
# 在浏览器中打开 http://127.0.0.1:8080
```

### REST API

```bash
# 搜索 API
curl "http://127.0.0.1:8080/api/search?q=机器学习&method=hybrid&top_k=5"

# 统计 API
curl "http://127.0.0.1:8080/api/stats"
```

---

## 📖 详细使用指南

### CLI 命令

| 命令 | 描述 |
|------|------|
| `index <路径>` | 索引文件或目录 |
| `search <查询>` | 搜索索引 |
| `interactive` | 交互式搜索 REPL |
| `web` | 启动 Web 搜索界面 |
| `stats` | 显示索引统计信息 |
| `serve <索引>` | 加载索引并启动 Web 界面 |

### Python API

```python
from reasonindex.indexer.indexer import DocumentIndex
from reasonindex.search.engine import SearchEngine

# 创建并构建索引
index = DocumentIndex(chunk_strategy="semantic", chunk_size=512)
index.add_directory("./my_documents")
index.build_index()

# 保存索引
index.save("my_index.idx")

# 搜索
engine = SearchEngine(index)
results = engine.search("人工智能", top_k=5, method="hybrid")

for r in results:
    print(f"[{r['score']:.4f}] {r['metadata']['filename']}")
    print(f"  {r['text'][:200]}...\n")
```

### 分块策略

| 策略 | 适用场景 |
|------|----------|
| `semantic` | 带标题的 Markdown/文档（默认） |
| `paragraph` | 文章、论文、文档 |
| `sentence` | 对话数据、问答 |
| `fixed` | 均匀分块、代码文件 |

---

## 💡 设计思路与迭代规划

### 设计理念
- **本地优先**：所有处理在本地完成，无云端依赖
- **零依赖**：兼容任何 Python 3.8+ 环境
- **可扩展**：清晰的架构，便于添加新解析器和评分方法
- **隐私保护**：数据不离开本机

### 迭代规划
- [ ] 模糊匹配支持
- [ ] PDF 解析器（仅使用标准库）
- [ ] 增量索引更新
- [ ] 查询建议/自动补全
- [ ] 结果导出为 JSON/CSV
- [ ] Docker 支持

---

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加新功能'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 发起 Pull Request

### 提交规范
遵循 [Conventional Commits](https://www.conventionalcommits.org/)：
- `feat:` 新功能
- `fix:` 修复 Bug
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

---

## 📄 开源协议

本项目基于 MIT 协议开源。详见 [LICENSE](LICENSE) 文件。

---

<a id="繁體中文"></a>

## 🎉 專案介紹

**ReasonIndex** 是一款輕量級、零依賴的 Python CLI 文檔索引與智能檢索工具。靈感來源於最新的推理式 RAG（檢索增強生成）技術，它實現了**混合 TF-IDF + BM25 評分引擎**，並融合查詢覆蓋率分析——完全基於 Python 標準庫構建。

### 💡 為什麼選擇 ReasonIndex？

- **零外部依賴** — 只需 Python 3.8+ 即可運行，無需 pip install
- **多格式支援** — TXT、Markdown、JSON、CSV、HTML 及 30+ 種程式語言
- **混合評分** — 結合 TF-IDF、BM25 和查詢覆蓋率進行智能排序
- **內建 Web UI** — 即開即用的搜尋介面 + REST API，無需前端建構
- **互動式 TUI** — 終端搜尋，即時評分視覺化

### 🌟 核心差異化

與需要 GPU 和嵌入模型的向量 RAG 方案不同，ReasonIndex 使用**純演算法推理**，以最少的資源消耗提供快速、準確的搜尋結果。非常適合本地優先工作流、離線環境和隱私敏感場景。

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📄 **多格式解析** | TXT、MD、JSON、CSV、HTML 及 30+ 種程式語言 |
| 🔪 **智能分塊** | 4 種策略：語義、段落、句子、固定大小（支援重疊） |
| 🧮 **TF-IDF 評分** | 經典詞頻-逆文檔頻率排序 |
| 📊 **BM25 排序** | Okapi BM25，可調 k1 和 b 參數 |
| 🧠 **混合推理** | 組合評分：40% TF-IDF + 40% BM25 + 20% 查詢覆蓋率 |
| 🌐 **Web 搜尋介面** | 內建暗色主題搜尋介面 + REST API |
| 💻 **互動式 TUI** | 終端搜尋，帶評分條、高亮和統計 |
| 💾 **索引持久化** | JSON 格式保存/載入索引，即開即用 |
| 📁 **目錄掃描** | 遞迴目錄索引，支援副檔名過濾 |
| 🚀 **零依賴** | 純 Python 標準庫，無需安裝任何第三方套件 |

---

## 🚀 快速開始

### 安裝

無需安裝！克隆即可運行：

```bash
git clone https://github.com/gitstq/ReasonIndex.git
cd ReasonIndex
```

### 索引文檔

```bash
# 索引目錄並保存索引
PYTHONPATH=src python src/reasonindex/cli.py index ./docs -o my_index.idx

# 索引後立即搜尋
PYTHONPATH=src python src/reasonindex/cli.py index ./docs -o my_index.idx --query "機器學習"

# 自訂分塊參數
PYTHONPATH=src python src/reasonindex/cli.py index ./docs --strategy semantic --chunk-size 256 --overlap 32
```

### 搜尋

```bash
# 快速搜尋
PYTHONPATH=src python src/reasonindex/cli.py search "你的查詢" -i my_index.idx

# 使用 BM25 方法搜尋
PYTHONPATH=src python src/reasonindex/cli.py search "資料庫優化" -i my_index.idx --method bm25

# 互動式搜尋模式
PYTHONPATH=src python src/reasonindex/cli.py interactive -i my_index.idx
```

### Web 介面

```bash
# 啟動 Web 搜尋介面
PYTHONPATH=src python src/reasonindex/cli.py web -i my_index.idx --port 8080
# 在瀏覽器中開啟 http://127.0.0.1:8080
```

### REST API

```bash
# 搜尋 API
curl "http://127.0.0.1:8080/api/search?q=機器學習&method=hybrid&top_k=5"

# 統計 API
curl "http://127.0.0.1:8080/api/stats"
```

---

## 📖 詳細使用指南

### CLI 命令

| 命令 | 描述 |
|------|------|
| `index <路徑>` | 索引檔案或目錄 |
| `search <查詢>` | 搜尋索引 |
| `interactive` | 互動式搜尋 REPL |
| `web` | 啟動 Web 搜尋介面 |
| `stats` | 顯示索引統計資訊 |
| `serve <索引>` | 載入索引並啟動 Web 介面 |

### Python API

```python
from reasonindex.indexer.indexer import DocumentIndex
from reasonindex.search.engine import SearchEngine

# 建立並構建索引
index = DocumentIndex(chunk_strategy="semantic", chunk_size=512)
index.add_directory("./my_documents")
index.build_index()

# 保存索引
index.save("my_index.idx")

# 搜尋
engine = SearchEngine(index)
results = engine.search("人工智慧", top_k=5, method="hybrid")

for r in results:
    print(f"[{r['score']:.4f}] {r['metadata']['filename']}")
    print(f"  {r['text'][:200]}...\n")
```

---

## 💡 設計思路與迭代規劃

### 設計理念
- **本地優先**：所有處理在本地完成，無雲端依賴
- **零依賴**：相容任何 Python 3.8+ 環境
- **可擴展**：清晰的架構，便於新增解析器和評分方法
- **隱私保護**：資料不離開本機

### 迭代規劃
- [ ] 模糊匹配支援
- [ ] PDF 解析器（僅使用標準庫）
- [ ] 增量索引更新
- [ ] 查詢建議/自動補全
- [ ] 結果匯出為 JSON/CSV
- [ ] Docker 支援

---

## 🤝 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. Fork 本倉庫
2. 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: 新增功能'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 發起 Pull Request

### 提交規範
遵循 [Conventional Commits](https://www.conventionalcommits.org/)：
- `feat:` 新功能
- `fix:` 修復 Bug
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關

---

## 📄 開源協議

本專案基於 MIT 協議開源。詳見 [LICENSE](LICENSE) 檔案。
