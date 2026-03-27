from typing import List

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

    return preview_items
