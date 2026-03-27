from pathlib import Path

from core.undo_store import FileUndoStore
from plugins.rename_tool.controller import RenameController

from core.rename_engine import execute_rename_batch, undo_rename_batch


def test_execute_rename_batch_uses_temporary_names_for_swaps(tmp_path: Path):
    left = tmp_path / "a.txt"
    right = tmp_path / "b.txt"
    left.write_text("left", encoding="utf-8")
    right.write_text("right", encoding="utf-8")

    execute_rename_batch(
        [
            (left, tmp_path / "b.txt"),
            (right, tmp_path / "a.txt"),
        ]
    )

    assert (tmp_path / "a.txt").read_text(encoding="utf-8") == "right"
    assert (tmp_path / "b.txt").read_text(encoding="utf-8") == "left"


def test_undo_rename_batch_restores_latest_successful_batch(tmp_path: Path):
    source = tmp_path / "chapter.txt"
    source.write_text("content", encoding="utf-8")

    pairs = [(source, tmp_path / "01-chapter.txt")]
    execute_rename_batch(pairs)
    undo_rename_batch([(tmp_path / "chapter.txt", tmp_path / "01-chapter.txt")])

    assert source.exists()


def test_controller_execute_and_undo_round_trip(tmp_path: Path):
    source = tmp_path / "cover.png"
    source.write_text("cover", encoding="utf-8")
    controller = RenameController(
        undo_store=FileUndoStore(tmp_path / "undo.json"),
    )

    controller.import_paths([source])
    controller.execute()
    assert (tmp_path / "01-cover.png").exists()

    controller.undo_last_batch()
    assert source.exists()
