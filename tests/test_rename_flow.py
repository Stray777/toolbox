from pathlib import Path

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
