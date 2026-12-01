"""CodSpeed benchmarks for the docs engine that renders the documentation site.

Run with ``uv run pytest tests/benchmarks --codspeed``. Without ``--codspeed``
each benchmark runs once as a regular test.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from native.engine.parser import (
    extract_toc_data,
    parse_and_render,
    render_markdown_chunk,
)

if TYPE_CHECKING:
    from pytest_codspeed import BenchmarkFixture

DOCS_DIR = Path(__file__).parent.parent.parent / "docs"


def _read_doc(rel: str) -> str:
    text = (DOCS_DIR / rel).read_text()
    return re.sub(r"^---.*?---\n", "", text, count=1, flags=re.DOTALL)


DOCS = {
    "button": "components/button.md",
    "attachment": "components/attachment.md",
    "table": "components/table.md",
}


@pytest.mark.parametrize("rel", DOCS.values(), ids=DOCS.keys())
def test_parse_and_render(benchmark: BenchmarkFixture, rel: str) -> None:
    body = _read_doc(rel)
    pieces = benchmark(parse_and_render, body)
    assert pieces


@pytest.mark.parametrize("rel", DOCS.values(), ids=DOCS.keys())
def test_extract_toc_data(benchmark: BenchmarkFixture, rel: str) -> None:
    body = _read_doc(rel)
    toc = benchmark(extract_toc_data, body)
    assert toc


_TABLE_MARKDOWN = "## Props\n\n" + "\n\n".join(
    "| Prop | Type | Default |\n| --- | --- | --- |\n"
    + "\n".join(f"| `prop_{t}_{i}` | `str` | `None` |" for i in range(10))
    for t in range(5)
)


def test_render_markdown_chunk_tables(benchmark: BenchmarkFixture) -> None:
    benchmark(render_markdown_chunk, _TABLE_MARKDOWN)
