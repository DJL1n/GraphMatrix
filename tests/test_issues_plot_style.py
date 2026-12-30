"""ISSUES.md: inspector Type reflects and edits the selected plot style."""

from __future__ import annotations

from typing import Any

import pytest

pytest.importorskip("gpui_toolkit")

from gpui_toolkit import Event

from graphmatrix.gpui.app import build_app


class FakeContext:
    def __init__(self) -> None:
        self.ops: list[dict[str, Any]] = []

    def acknowledge(self, event: Any) -> None:
        pass

    def patch(self, ops: Any, *, request_id: str | None = None) -> None:
        self.ops = list(ops)

    def reject(self, event: Any, code: str, message: str) -> None:
        pass


def _app(tmp_path, monkeypatch):
    monkeypatch.setenv("GRAPHMATRIX_GPUI_PREFS", str(tmp_path / "prefs.json"))
    return build_app()


def _fire(app, action: str, payload: dict[str, Any] | None = None) -> None:
    app.on_action(
        Event("evt", 1, "node", "click", action, dict(payload or {})), FakeContext()
    )


def _walk(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def test_inspector_type_shows_selected_plot_style_and_layout_is_separate(
    tmp_path, monkeypatch
):
    app = _app(tmp_path, monkeypatch)
    graph = app.state.active_graph
    assert graph is not None
    plot = graph.first_layer.plots[0]
    plot.style = "scatter"
    app.state.select("plot:0:0")
    inspector = app._views.inspector_node().to_spec()
    nodes = list(_walk(inspector))
    type_field = next(
        node
        for node in nodes
        if node.get("kind") == "select" and node.get("id") == "figure-type"
    )
    layout_field = next(
        node
        for node in nodes
        if node.get("kind") == "select" and node.get("id") == "figure-layout"
    )
    assert type_field["value"] == "scatter"
    assert type_field["label"] == "Type"
    assert layout_field["value"] == graph.graph_type
    assert layout_field["label"] == "Layout"


def test_plot_style_changes_from_inspector_and_dialog_lists_styles(
    tmp_path, monkeypatch
):
    app = _app(tmp_path, monkeypatch)
    graph = app.state.active_graph
    _fire(app, "ui.set_plot_style:scatter")
    assert str(graph.first_layer.plots[0].style) == "scatter"
    # The layout template was not conflated with the plot style.
    assert graph.graph_type == "simple"
    _fire(app, "graph.type")
    dialog = app._views.dialog_node(app._dialog_section).to_spec()
    cards = [node for node in _walk(dialog) if node.get("kind") == "selectable_card"]
    titles = {card.get("title") for card in cards}
    assert "Scatter" in titles
    assert "Heatmap" in titles
    assert "Simple" in titles
    scatter = next(card for card in cards if card.get("title") == "Scatter")
    assert scatter["selected"] is True
    _fire(app, "ui.set_plot_style:bar")
    assert str(graph.first_layer.plots[0].style) == "bar"
    assert app.open_dialog == "graph_type"
