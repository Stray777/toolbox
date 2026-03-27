from core.models import RenameItem
from core.natural_sort import natural_sort_key


def build_items_from_paths(paths, sort_mode):
    ordered_paths = list(paths)

    if sort_mode == "natural":
        ordered_paths.sort(key=lambda current: natural_sort_key(current.name))

    items = []
    for index, path in enumerate(ordered_paths, start=1):
        items.append(
            RenameItem(
                id=str(index),
                path=path,
                original_name=path.name,
                is_dir=path.is_dir(),
                level=0,
                order=index - 1,
            )
        )

    return items
