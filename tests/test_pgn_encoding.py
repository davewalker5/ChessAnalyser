"""Tests for PGN interchange with a non-UTF-8 system encoding."""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from chess_analyser.pgn import pgn_export, pgn_import


def local_open(path, mode, encoding=None):
    """Use Latin-1 for files opened with the system encoding."""
    return open(path, mode, encoding="latin-1" if encoding in (None, "locale") else encoding)


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "latin-1"])
def test_import_preserves_player_name(tmp_path: Path, monkeypatch, encoding: str) -> None:
    path = tmp_path / "input.pgn"
    path.write_text('[White "Test-é"]\n\n1. e4 *\n', encoding=encoding)
    items = [
        SimpleNamespace(id=i, name=name, is_pgn=name == "White", default_value="?")
        for i, name in enumerate(("White", "PGN", "FEN"), 1)
    ]
    store = Mock()
    monkeypatch.setattr(pgn_import, "open", local_open, raising=False)
    monkeypatch.setattr(pgn_import, "list_metadata_items", lambda: items)
    monkeypatch.setattr(pgn_import, "store_game", store)

    pgn_import.import_pgn({"pgn": path, "reference": "sample", "verbose": False})
    assert store.call_args.args[1]["White"]["value"] == "Test-é"


def test_export_writes_utf8(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / "output.pgn"
    game = SimpleNamespace(moves=[SimpleNamespace(san="e4")])
    monkeypatch.setattr(pgn_export, "open", local_open, raising=False)
    monkeypatch.setattr(pgn_export, "load_game", lambda _: game)
    monkeypatch.setattr(pgn_export, "load_game_information", lambda *_: [["White", "Test-雪"]])

    pgn_export.export_pgn({"pgn": path, "reference": "sample", "engine": None, "verbose": False})
    assert '[White "Test-雪"]' in path.read_text(encoding="utf-8")
