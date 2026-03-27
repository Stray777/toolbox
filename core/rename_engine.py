from pathlib import Path
from typing import Iterable, List, Tuple
from uuid import uuid4

from core.models import PreviewItem, RenameItem, RenameRule


def build_preview(items: List[RenameItem], rule: RenameRule) -> List[PreviewItem]:
    sibling_counters = []
    preview_items = []

    for item in sorted(items, key=lambda current: current.order):
        while len(sibling_counters) <= item.level:
            sibling_counters.append(rule.start - 1)

        sibling_counters[item.level] += 1
        del sibling_counters[item.level + 1 :]

        segments = [str(value).zfill(rule.width) for value in sibling_counters]
        number = rule.separator.join(segments)
        target_name = rule.template.format(num=number, name=item.original_name)
        target_path = item.path.with_name(target_name)

        preview_items.append(
            PreviewItem(
                id=item.id,
                source_path=item.path,
                target_name=target_name,
                target_path=target_path,
                is_dir=item.is_dir,
                level=item.level,
            )
        )

    _mark_duplicate_targets(preview_items)
    return preview_items


def execute_rename_batch(pairs: Iterable[Tuple[Path, Path]]) -> List[Tuple[Path, Path]]:
    rename_pairs = list(pairs)
    staged_pairs = []

    for source, _target in rename_pairs:
        temporary_name = ".toolbox-tmp-{0}{1}".format(uuid4().hex, source.suffix)
        temporary_path = source.with_name(temporary_name)
        source.rename(temporary_path)
        staged_pairs.append((source, temporary_path))

    staged_lookup = dict(staged_pairs)

    for source, target in rename_pairs:
        staged_lookup[source].rename(target)

    return rename_pairs


def undo_rename_batch(entries: Iterable[Tuple[Path, Path]]) -> List[Tuple[Path, Path]]:
    reverse_pairs = []

    for old_path, new_path in entries:
        if new_path.exists():
            reverse_pairs.append((new_path, old_path))

    return execute_rename_batch(reverse_pairs)


def _mark_duplicate_targets(preview_items: List[PreviewItem]) -> None:
    grouped = {}

    for item in preview_items:
        grouped.setdefault(item.target_path, []).append(item)

    for duplicates in grouped.values():
        if len(duplicates) > 1:
            for item in duplicates:
                item.status = "conflict"
                item.message = "Duplicate target path"
