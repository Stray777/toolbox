from pathlib import Path

from core.models import PreviewItem
from plugins.rename_tool.tree_view import build_issue_summary, build_tree_rows


def test_build_tree_rows_exposes_only_final_name_and_icon_kind():
    preview = [
        PreviewItem(
            id="1",
            source_path=Path("/tmp/chapter"),
            target_name="01-chapter",
            target_path=Path("/tmp/01-chapter"),
            is_dir=True,
            level=0,
            status="ok",
            message="",
        ),
        PreviewItem(
            id="2",
            source_path=Path("/tmp/image.png"),
            target_name="01-01-image.png",
            target_path=Path("/tmp/01-01-image.png"),
            is_dir=False,
            level=1,
            status="ok",
            message="",
        ),
    ]

    rows = build_tree_rows(preview)

    assert rows[0].label == "01-chapter"
    assert rows[0].icon_kind == "folder"
    assert rows[1].label == "01-01-image.png"
    assert not hasattr(rows[0], "original_name")


def test_build_issue_summary_reports_conflicts():
    preview = [
        PreviewItem(
            id="1",
            source_path=Path("/tmp/a"),
            target_name="same",
            target_path=Path("/tmp/same"),
            is_dir=False,
            level=0,
            status="conflict",
            message="Duplicate target path",
        ),
        PreviewItem(
            id="2",
            source_path=Path("/tmp/b"),
            target_name="same",
            target_path=Path("/tmp/same"),
            is_dir=False,
            level=0,
            status="conflict",
            message="Duplicate target path",
        ),
    ]

    assert build_issue_summary(preview) == "2 issue(s): Duplicate target path"
