"""Timeline: branching undo tree tests (core + panel)."""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from graphmatrix.core.commands import AddWorkbookCommand, CommandStack
from graphmatrix.core.model import Project, Workbook


def _push_book(stack: CommandStack, project: Project, name: str):
    return stack.push(AddWorkbookCommand(project, Workbook(name)))


def test_timeline_is_a_tree_with_root_and_active_path():
    project = Project()
    stack = CommandStack()
    assert stack.root.is_root and stack.current is stack.root
    assert stack.timeline == [stack.root]
    assert not stack.can_undo and not stack.can_redo

    _push_book(stack, project, "A")
    _push_book(stack, project, "B")
    assert [w.name for w in project.workbooks] == ["A", "B"]
    assert [n.label for n in stack.active_path()] == [
        "Start",
        "Add Workbook",
        "Add Workbook",
    ]
    assert stack.current.depth == 2
    snapshot = stack.timeline_dict()
    assert snapshot["root"] == stack.root.id
    assert snapshot["current"] == stack.current_id
    assert [n["id"] for n in snapshot["nodes"]] == [0, 1, 2]
    assert all(n["active"] for n in snapshot["nodes"])

    # Linear undo/redo still works and exposes labels.
    stack.undo()
    assert [w.name for w in project.workbooks] == ["A"]
    assert stack.redo_label == "Add Workbook"
    stack.undo()
    assert project.workbooks == []
    assert stack.can_redo and not stack.can_undo
    stack.redo()
    stack.redo()
    assert [w.name for w in project.workbooks] == ["A", "B"]


def test_branching_keeps_old_future_and_allows_jumping():
    project = Project()
    stack = CommandStack()
    _push_book(stack, project, "A")  # 1
    _push_book(stack, project, "B")  # 2
    stack.undo()
    _push_book(stack, project, "C")  # 3 — branch from A
    a_node, b_node, c_node = (stack.node(i) for i in (1, 2, 3))
    assert [w.name for w in project.workbooks] == ["A", "C"]
    assert [child.id for child in a_node.children] == [b_node.id, c_node.id]
    assert stack.current is c_node
    # C is a leaf, so ordinary Redo has nothing left on this branch.
    assert not stack.can_redo
    # B is still in the timeline as an abandoned branch.
    assert stack.is_active(b_node.id) is False

    # Jump to the abandoned branch: C is undone, B is re-executed.
    stack.goto(b_node.id)
    assert stack.current is b_node
    assert [w.name for w in project.workbooks] == ["A", "B"]
    assert stack.last_change == "jump"
    assert stack.is_active(b_node.id) and not stack.is_active(c_node.id)

    # Jump to the root (multiple undo in one step), then to the deepest node
    # of the C branch (undo/redo path replay).
    stack.goto(stack.root.id)
    assert project.workbooks == []
    assert stack.current is stack.root
    stack.goto(c_node.id)
    assert [w.name for w in project.workbooks] == ["A", "C"]
    assert stack.current is c_node

    # Jumping to the current node is a no-op.
    assert stack.goto(c_node.id) is c_node
    with pytest.raises(ValueError, match="no timeline node"):
        stack.goto(9999)


def test_branch_from_middle_node_and_undo_after_branching():
    project = Project()
    stack = CommandStack()
    _push_book(stack, project, "A")  # 1
    _push_book(stack, project, "B")  # 2
    _push_book(stack, project, "C")  # 3
    stack.undo()  # current B
    _push_book(stack, project, "D")  # 4 — sibling of C under B
    b_node, c_node, d_node = stack.node(2), stack.node(3), stack.node(4)
    assert [child.id for child in b_node.children] == [c_node.id, d_node.id]
    assert [w.name for w in project.workbooks] == ["A", "B", "D"]
    # Back to C: D undone, C re-executed.
    stack.goto(c_node.id)
    assert [w.name for w in project.workbooks] == ["A", "B", "C"]
    # And back to D.
    stack.goto(d_node.id)
    assert [w.name for w in project.workbooks] == ["A", "B", "D"]
    # Normal undo from D walks back up through B and A.
    stack.undo()
    assert [w.name for w in project.workbooks] == ["A", "B"]
    stack.undo()
    assert [w.name for w in project.workbooks] == ["A"]
    stack.undo()
    assert project.workbooks == []
    assert not stack.can_undo


def test_redo_prefers_last_active_child():
    project = Project()
    stack = CommandStack()
    _push_book(stack, project, "A")  # 1
    _push_book(stack, project, "B")  # 2
    stack.undo()
    _push_book(stack, project, "C")  # 3
    stack.undo()  # at A, last active child is C
    stack.redo()
    assert [w.name for w in project.workbooks] == ["A", "C"]
    # Jump to B and back to A: the undo records B as last active child.
    stack.goto(2)
    assert [w.name for w in project.workbooks] == ["A", "B"]
    stack.goto(1)
    assert [w.name for w in project.workbooks] == ["A"]
    stack.redo()
    assert [w.name for w in project.workbooks] == ["A", "B"]


def test_goto_notifies_listeners_but_not_macro_push_listeners():
    project = Project()
    stack = CommandStack()
    changes: list[str] = []
    pushed: list[str] = []
    stack.subscribe(lambda: changes.append(stack.last_change))
    stack.subscribe_push(lambda cmd: pushed.append(cmd.label))
    _push_book(stack, project, "A")
    _push_book(stack, project, "B")
    changes.clear()
    pushed.clear()
    stack.goto(1)
    assert changes == ["jump"]
    assert pushed == []
    stack.undo()
    assert changes == ["jump", "undo"]
    assert pushed == []


def test_clear_resets_timeline():
    project = Project()
    stack = CommandStack()
    _push_book(stack, project, "A")
    changes: list[int] = []
    stack.subscribe(lambda: changes.append(1))
    stack.clear()
    assert stack.timeline == [stack.root]
    assert stack.current is stack.root
    assert not stack.can_undo and not stack.can_redo
    assert stack.timeline_dict()["current"] == stack.root.id
    assert changes == [1]


def test_limit_drops_old_branches_but_keeps_active_path():
    project = Project()
    stack = CommandStack(limit=2)
    _push_book(stack, project, "A")  # 1
    _push_book(stack, project, "B")  # 2
    stack.undo()
    _push_book(stack, project, "C")  # 3 branches, total 3 nodes > limit 2
    # At most `limit` commands are retained off the root; current path works.
    assert len(stack.timeline) - 1 <= 2
    assert [w.name for w in project.workbooks] == ["A", "C"]
    assert stack.can_undo
    stack.undo()
    stack.undo()
    assert project.workbooks == []
