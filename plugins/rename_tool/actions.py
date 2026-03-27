from core.models import RenameItem
from core.natural_sort import natural_sort_key


def build_items_from_paths(paths, sort_mode, start_id=1):
    ordered_paths = list(paths)

    if sort_mode == "natural":
        ordered_paths.sort(key=lambda current: natural_sort_key(current.name))
    elif sort_mode == "modified":
        ordered_paths.sort(key=lambda current: current.stat().st_mtime)

    items = []
    for index, path in enumerate(ordered_paths, start=start_id):
        items.append(
            RenameItem(
                id=str(index),
                path=path,
                original_name=path.name,
                is_dir=path.is_dir(),
                level=0,
                order=index - start_id,
            )
        )

    return items


def reindex_items(items):
    for index, item in enumerate(items):
        item.order = index


def sort_items(items, sort_mode):
    if sort_mode == "自然排序":
        items.sort(key=lambda item: natural_sort_key(item.path.name))
    elif sort_mode == "导入顺序":
        pass  # keep original order
    elif sort_mode == "修改时间":
        items.sort(key=lambda item: item.path.stat().st_mtime)

    reindex_items(items)
