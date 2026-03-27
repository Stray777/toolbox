from dataclasses import dataclass


@dataclass(frozen=True)
class TreeRow:
    item_id: str
    label: str
    icon_kind: str
    level: int
    status: str


def build_tree_rows(preview_items):
    return [
        TreeRow(
            item_id=item.id,
            label=item.target_name,
            icon_kind="folder" if item.is_dir else "file",
            level=item.level,
            status=item.status,
        )
        for item in preview_items
    ]
