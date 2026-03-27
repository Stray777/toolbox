from pathlib import Path

from core.rename_engine import execute_rename_batch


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
