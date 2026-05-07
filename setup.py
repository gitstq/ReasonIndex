#!/usr/bin/env python3
"""
ReasonIndex - Lightweight Reasoning-based Document Index & Intelligent Search Engine

A zero-dependency Python CLI tool for document indexing, chunking, and intelligent
retrieval using TF-IDF + BM25 hybrid scoring with reasoning-based re-ranking.

Zero external dependencies - uses only Python standard library.
"""

from setuptools import setup, find_packages

setup(
    name="reasonindex",
    version="1.0.0",
    description="Lightweight Reasoning-based Document Index & Intelligent Search Engine",
    long_description=open("README.md", encoding="utf-8").read() if __import__("os").path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    author="gitstq",
    license="MIT",
    python_requires=">=3.8",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    entry_points={
        "console_scripts": [
            "reasonindex=reasonindex.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Text Processing :: Indexing",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Environment :: Console",
    ],
    keywords=["search", "index", "document", "tfidf", "bm25", "rag", "cli", "zero-dependency"],
)
