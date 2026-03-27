from pathlib import Path

from core.models import RenameItem, RenameRule
from core.rename_engine import build_preview


def test_build_preview_generates_nested_numbering(tmp_path: Path):
    items = [
        RenameItem(
            id="1",
            path=tmp_path / "chapter",
            original_name="chapter",
            is_dir=True,
            level=0,
            order=0,
        ),
        RenameItem(
            id="2",
            path=tmp_path / "image_a.png",
            original_name="image_a.png",
            is_dir=False,
            level=1,
            order=1,
        ),
        RenameItem(
            id="3",
            path=tmp_path / "image_b.png",
            original_name="image_b.png",
            is_dir=False,
            level=1,
            order=2,
        ),
    ]
    rule = RenameRule(
        start=1,
        width=2,
        separator="-",
        mode="default",
        template="{num}-{name}",
        strip_prefix=False,
        sort_mode="manual",
    )

    preview = build_preview(items, rule)

    assert [item.target_name for item in preview] == [
        "01-chapter",
        "01-01-image_a.png",
        "01-02-image_b.png",
    ]


def test_build_preview_marks_duplicate_targets_as_conflicts(tmp_path: Path):
    items = [
        RenameItem(
            id="1",
            path=tmp_path / "a.txt",
            original_name="same.txt",
            is_dir=False,
            level=0,
            order=0,
        ),
        RenameItem(
            id="2",
            path=tmp_path / "b.txt",
            original_name="same.txt",
            is_dir=False,
            level=0,
            order=1,
        ),
    ]
    rule = RenameRule(
        start=1,
        width=0,
        separator="",
        mode="custom",
        template="{name}",
        strip_prefix=False,
        sort_mode="manual",
    )

    preview = build_preview(items, rule)

    assert [item.status for item in preview] == ["conflict", "conflict"]


def test_build_preview_strips_numeric_prefix_when_enabled(tmp_path: Path):
    items = [
        RenameItem(
            id="1",
            path=tmp_path / "01-cover.png",
            original_name="01-cover.png",
            is_dir=False,
            level=0,
            order=0,
        )
    ]
    rule = RenameRule(
        start=1,
        width=2,
        separator="-",
        mode="default",
        template="{num}-{name}",
        strip_prefix=True,
        sort_mode="manual",
    )

    preview = build_preview(items, rule)

    assert preview[0].target_name == "01-cover.png"


def test_build_preview_uses_custom_template(tmp_path: Path):
    items = [
        RenameItem(
            id="1",
            path=tmp_path / "cover.png",
            original_name="cover.png",
            is_dir=False,
            level=0,
            order=0,
        )
    ]
    rule = RenameRule(
        start=3,
        width=2,
        separator="-",
        mode="custom",
        template="Chapter-{num}-{name}",
        strip_prefix=False,
        sort_mode="manual",
    )

    preview = build_preview(items, rule)

    assert preview[0].target_name == "Chapter-03-cover.png"
