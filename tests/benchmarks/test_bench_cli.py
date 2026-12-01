"""CodSpeed benchmarks for the ``buridan`` CLI (the published PyPI package).

Run with ``uv run pytest tests/benchmarks --codspeed``. Without ``--codspeed``
each benchmark runs once as a regular test.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from cli.main import (
    THEME_END_SENTINEL,
    THEME_START_SENTINEL,
    generate_theme_css,
    patch_rxconfig,
    resolve_dependencies,
    splice_theme_block,
)
from cli.preset_codec import BASE62_ALPHABET, SHIFT_V2, VERSION_V2
from cli.tailwind_config import TAILWIND_CONFIG_SNIPPET
from native.registry.components import COMPONENT_REGISTRY

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_codspeed import BenchmarkFixture


def _encode_v2(
    *,
    style: int,
    radius: int,
    base: int,
    color: int,
    chart: int,
    font: int,
) -> str:
    packed = (
        (VERSION_V2 << 28)
        | (style << SHIFT_V2["style"])
        | (radius << SHIFT_V2["radius"])
        | (base << SHIFT_V2["base"])
        | (color << SHIFT_V2["color"])
        | (chart << SHIFT_V2["chart"])
        | (font << SHIFT_V2["font"])
    )
    out = ""
    while packed:
        packed, rem = divmod(packed, 62)
        out = BASE62_ALPHABET[rem] + out
    return out


PRESETS = {
    "default": "b0",
    "custom": _encode_v2(style=2, radius=3, base=4, color=5, chart=7, font=9),
}


@pytest.mark.parametrize("preset", PRESETS.values(), ids=PRESETS.keys())
def test_generate_theme_css(benchmark: BenchmarkFixture, preset: str) -> None:
    css = benchmark(generate_theme_css, preset)
    assert css.startswith(":root {")


DEPENDENCY_CASES = {
    "single": ["button"],
    "several": ["attachment", "button_group", "menu", "input_group", "field"],
    "all": sorted(COMPONENT_REGISTRY),
}


@pytest.mark.parametrize(
    "components",
    DEPENDENCY_CASES.values(),
    ids=DEPENDENCY_CASES.keys(),
)
def test_resolve_dependencies(
    benchmark: BenchmarkFixture,
    components: list[str],
) -> None:
    files, installed = benchmark(resolve_dependencies, components, COMPONENT_REGISTRY)
    assert files
    assert installed


_THEME_CSS = generate_theme_css(PRESETS["custom"])
_USER_CSS = "\n".join(
    f".user-class-{i} {{\n    color: var(--primary);\n    padding: {i}px;\n}}\n"
    for i in range(200)
)
GLOBALS_CSS = {
    "fresh": '@import "tailwindcss";\n\n' + _USER_CSS,
    "managed": (
        '@import "tailwindcss";\n\n'
        f"{THEME_START_SENTINEL}\n{generate_theme_css('b0')}\n{THEME_END_SENTINEL}\n\n"
        + _USER_CSS
    ),
    "legacy": '@import "tailwindcss";\n\n'
    + _USER_CSS
    + "\n"
    + generate_theme_css("b0"),
}


@pytest.mark.parametrize("current", GLOBALS_CSS.values(), ids=GLOBALS_CSS.keys())
def test_splice_theme_block(benchmark: BenchmarkFixture, current: str) -> None:
    out = benchmark(splice_theme_block, current, _THEME_CSS)
    assert out.count(THEME_START_SENTINEL) == 1


_INJECTED_SNIPPET = TAILWIND_CONFIG_SNIPPET.strip().rstrip(",")

RXCONFIGS = {
    "no_plugins": 'import reflex as rx\n\nconfig = rx.Config(\n    app_name="demo",\n)\n',
    "duplicate_plugins": (
        "import reflex as rx\n"
        "from reflex.plugins.shared_tailwind import TailwindConfig\n\n"
        "config = rx.Config(\n"
        '    app_name="demo",\n'
        "    plugins=[\n"
        "        rx.plugins.SitemapPlugin(),\n"
        "        # rx.plugins.TailwindV4Plugin(),\n"
        + "\n".join(f"{_INJECTED_SNIPPET}," for _ in range(3))
        + "\n    ],\n)\n"
    ),
}


@pytest.mark.parametrize("content", RXCONFIGS.values(), ids=RXCONFIGS.keys())
def test_patch_rxconfig(
    benchmark: BenchmarkFixture,
    tmp_path: Path,
    content: str,
) -> None:
    config_path = tmp_path / "rxconfig.py"

    def setup() -> tuple[tuple[Path], dict[str, object]]:
        config_path.write_text(content)
        return (config_path,), {}

    benchmark.pedantic(patch_rxconfig, setup=setup, rounds=20)
    active = [
        line
        for line in config_path.read_text().splitlines()
        if "TailwindV4Plugin(" in line and not line.lstrip().startswith("#")
    ]
    assert len(active) == 1
