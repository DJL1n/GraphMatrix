"""Graph-layout UI (types, tree actions, properties) and MCP control-panel tests."""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# -- model + command ---------------------------------------------------------


def test_graph_type_syncs_layout_and_roundtrips():
    from graphmatrix.core.model import Graph, GraphType

    graph = Graph("G")
    assert graph.graph_type == GraphType.SIMPLE.value
    assert (graph.layout_rows, graph.layout_cols) == (1, 1)

    graph.add_layer()
    graph.graph_type = GraphType.STACK.value
    graph.sync_layout()
    assert (graph.layout_rows, graph.layout_cols) == (2, 1)

    graph.add_layer()
    graph.sync_layout()
    assert (graph.layout_rows, graph.layout_cols) == (3, 1)

    graph.graph_type = GraphType.X_TWIN.value
    graph.sync_layout()
    assert (graph.layout_rows, graph.layout_cols) == (1, 3)

    graph.graph_type = GraphType.GRID.value
    graph.layout_rows, graph.layout_cols = 2, 2
    graph.sync_layout()
    assert (graph.layout_rows, graph.layout_cols) == (2, 2)

    graph.graph_type = GraphType.DOUBLE_Y.value
    graph.sync_layout()
    assert (graph.layout_rows, graph.layout_cols) == (1, 1)
    assert graph.num_layers == 3  # switching type never drops layers

    graph.first_layer.show_y_axis = False
    restored = Graph.from_dict(graph.to_dict())
    assert restored.graph_type == GraphType.DOUBLE_Y.value
    assert restored.panel_gap_x == graph.panel_gap_x
    assert restored.y_delta == graph.y_delta
    assert restored.first_layer.show_y_axis is False


def test_set_graph_type_command_is_undoable():
    from graphmatrix.core.commands import CommandStack, SetGraphTypeCommand
    from graphmatrix.core.model import Graph, GraphType

    graph = Graph("G")
    graph.add_layer()
    stack = CommandStack()
    stack.push(SetGraphTypeCommand(graph, GraphType.STACK.value))
    assert graph.graph_type == GraphType.STACK.value
    assert (graph.layout_rows, graph.layout_cols) == (2, 1)

    stack.undo()
    assert graph.graph_type == GraphType.SIMPLE.value
    assert (graph.layout_rows, graph.layout_cols) == (1, 1)

    stack.redo()
    assert graph.graph_type == GraphType.STACK.value
    assert (graph.layout_rows, graph.layout_cols) == (2, 1)


def test_mcp_summary_reports_graph_type():
    from graphmatrix.core.model import Graph, Project
    from graphmatrix.mcp_server import _summary

    project = Project("T")
    graph = Graph("G")
    graph.graph_type = "stack"
    graph.add_layer()
    graph.sync_layout()
    project.add_graph(graph)

    item = _summary(project)["graphs"][0]
    assert item["graph_type"] == "stack"
    assert item["layout"] == [2, 1]


# -- Project Explorer --------------------------------------------------------


def test_mcp_server_cli_options():
    from graphmatrix.mcp_server import build_parser

    default = build_parser().parse_args([])
    assert default.transport == "stdio"
    assert default.port == 8765

    parsed = build_parser().parse_args(
        ["--transport", "http", "--host", "0.0.0.0", "--port", "9000", "--no-banner"]
    )
    assert parsed.transport == "http"
    assert parsed.host == "0.0.0.0"
    assert parsed.port == 9000
    assert parsed.no_banner is True
