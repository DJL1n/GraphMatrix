"""M11 tests: live / streaming data board — LiveFileSource tailing and the
controller's command-driven sheet append."""

from __future__ import annotations

import os

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from graphmatrix.core.live import LiveFileSource, looks_numeric


def write(path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


# -- LiveFileSource --------------------------------------------------------------


def test_header_and_numeric_poll(tmp_path):
    path = tmp_path / "stream.csv"
    write(path, "t,sig\n0.0,1.0\n0.5,2.0\n")
    src = LiveFileSource(path)
    assert src.columns() == ["t", "sig"]
    rows = src.poll()
    assert rows == [[0.0, 1.0], [0.5, 2.0]]
    # No new data → empty
    assert src.poll() == []
    # More data arrives
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("1.0,3.0\n")
    rows = src.poll()
    assert rows == [[1.0, 3.0]]


def test_crlf_files_are_tailed_with_exact_byte_offsets(tmp_path):
    """Windows writes "\r\n"; the tailer must not drift on the offsets."""
    path = tmp_path / "stream.csv"
    path.write_bytes(b"t,sig\r\n0.0,1.0\r\n0.5,2.0\r\n")
    src = LiveFileSource(path)
    assert src.columns() == ["t", "sig"]
    assert src.poll() == [[0.0, 1.0], [0.5, 2.0]]
    assert src.poll() == []
    with open(path, "ab") as fh:
        fh.write(b"1.0,3.0\r\n")
    assert src.poll() == [[1.0, 3.0]]


def test_headerless_file_and_generic_columns(tmp_path):
    path = tmp_path / "raw.dat"
    write(path, "1 10\n2 20\n")
    src = LiveFileSource(path, delimiter=" ")
    assert src.columns() == ["C1", "C2"]
    assert src.poll() == [[1.0, 10.0], [2.0, 20.0]]


def test_ragged_and_non_numeric_fields_become_nan(tmp_path):
    path = tmp_path / "messy.csv"
    write(path, "a,b,c\n5\n1,NA\n")
    src = LiveFileSource(path)
    rows = src.poll()
    assert len(rows) == 2
    a, b = rows
    assert a == [5.0, np.nan, np.nan]  # short row padded to header width
    assert b[0] == 1.0 and np.isnan(b[1])  # non-numeric → NaN
    assert looks_numeric("1e-3") and not looks_numeric("NaN_text")


def test_truncation_restarts(tmp_path):
    path = tmp_path / "rotate.csv"
    write(path, "x\n1\n2\n")
    src = LiveFileSource(path)
    assert src.poll() == [[1.0], [2.0]]
    # Writer restarts (file shorter than the old offset).
    write(path, "x\n7\n")
    rows = src.poll()
    assert rows == [[7.0]]


def test_blank_lines_skipped(tmp_path):
    path = tmp_path / "blanks.csv"
    write(path, "x\n1\n\n\n3\n")
    src = LiveFileSource(path)
    assert src.poll() == [[1.0], [3.0]]
