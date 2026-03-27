from pathlib import Path

from core.models import RenameRule
from core.rename_engine import build_preview, execute_rename_batch, undo_rename_batch
from core.settings_store import JsonSettingsStore
from core.undo_store import FileUndoStore
from plugins.rename_tool.actions import build_items_from_paths, reindex_items, sort_items


class MemoryStore:
    def __init__(self):
        self.payload = None

    def save(self, payload):
        self.payload = payload

    def load(self, default=None):
        if self.payload is None:
            return default
        return self.payload


class RenameController:
    def __init__(self, settings_store=None, undo_store=None):
        self.items = []
        self.settings_store = settings_store or MemoryStore()
        self.undo_store = undo_store or MemoryStore()
        self.rule = RenameRule.default()
        self.preview_items = []
        self.status_message = "Ready"
        self.next_item_id = 1
        self._load_settings()

    def import_paths(self, paths):
        current_paths = [item.path for item in self.items]
        deduped_paths = []
        seen = {path.resolve() for path in current_paths if path.exists()}

        for path in paths:
            resolved = Path(path).resolve()
            if resolved not in seen:
                seen.add(resolved)
                deduped_paths.append(Path(path))

        new_items = build_items_from_paths(deduped_paths, "import", start_id=self.next_item_id)
        self.next_item_id += len(new_items)
        self.items.extend(new_items)
        self._apply_sort_mode()
        self.refresh_preview()
        self.status_message = "Imported {0} item(s)".format(len(deduped_paths))

    def refresh_preview(self):
        self.preview_items = build_preview(self.items, self.rule)
        self._save_settings()

    def indent_item(self, item_id):
        self.indent_items([item_id])

    def outdent_item(self, item_id):
        self.outdent_items([item_id])

    def move_item_up(self, item_id):
        self.move_items_up([item_id])

    def move_item_down(self, item_id):
        self.move_items_down([item_id])

    def indent_items(self, item_ids):
        if not item_ids:
            return

        indices = self._indices_for(item_ids)
        original_levels = [item.level for item in self.items]

        for index in indices:
            if index == 0:
                continue
            item = self.items[index]
            allowed_level = original_levels[index - 1] + 1
            item.level = min(item.level + 1, allowed_level)

        self.rule.sort_mode = "manual"
        self.refresh_preview()

    def outdent_items(self, item_ids):
        if not item_ids:
            return

        for index in self._indices_for(item_ids):
            item = self.items[index]
            item.level = max(0, item.level - 1)

        self.rule.sort_mode = "manual"
        self.refresh_preview()

    def move_items_up(self, item_ids):
        selected = set(item_ids)
        if not selected:
            return

        moved = False
        for index in range(1, len(self.items)):
            if self.items[index].id in selected and self.items[index - 1].id not in selected:
                self.items[index - 1], self.items[index] = self.items[index], self.items[index - 1]
                moved = True

        if moved:
            reindex_items(self.items)
            self.rule.sort_mode = "manual"
            self.refresh_preview()

    def move_items_down(self, item_ids):
        selected = set(item_ids)
        if not selected:
            return

        moved = False
        for index in range(len(self.items) - 2, -1, -1):
            if self.items[index].id in selected and self.items[index + 1].id not in selected:
                self.items[index], self.items[index + 1] = self.items[index + 1], self.items[index]
                moved = True

        if moved:
            reindex_items(self.items)
            self.rule.sort_mode = "manual"
            self.refresh_preview()

    def move_items_before(self, moving_ids, target_id):
        self._move_items_relative(moving_ids, target_id, before=True)

    def move_items_after(self, moving_ids, target_id):
        self._move_items_relative(moving_ids, target_id, before=False)

    def clear_items(self):
        self.items = []
        self.preview_items = []
        self.next_item_id = 1
        self.status_message = "Cleared"

    def update_rule(self, **changes):
        for key, value in changes.items():
            setattr(self.rule, key, value)

        if self.rule.sort_mode != "manual":
            self._apply_sort_mode()
        self.refresh_preview()

    def execute(self):
        self._ensure_preview_is_runnable()
        pairs = [(item.source_path, item.target_path) for item in self.preview_items]
        execute_rename_batch(pairs)
        self.undo_store.save(build_undo_payload(pairs))
        self.items = [
            item_from_preview(preview_item, index)
            for index, preview_item in enumerate(self.preview_items)
        ]
        self.status_message = "Rename completed"

    def undo_last_batch(self):
        payload = self.undo_store.load()
        if not payload:
            self.status_message = "No undo batch available"
            return

        entries = [(Path(entry["old_path"]), Path(entry["new_path"])) for entry in payload["entries"]]
        undo_rename_batch(entries)
        self.items = build_items_from_paths([old_path for old_path, _new_path in entries], "import")
        self.next_item_id = len(self.items) + 1
        self._apply_sort_mode()
        self.refresh_preview()
        self.status_message = "Undo completed"

    def _get_item(self, item_id):
        for item in self.items:
            if item.id == item_id:
                return item
        raise KeyError("Unknown item id: {0}".format(item_id))

    def _index_for(self, item_id):
        for index, item in enumerate(self.items):
            if item.id == item_id:
                return index
        raise KeyError("Unknown item id: {0}".format(item_id))

    def _indices_for(self, item_ids):
        lookup = set(item_ids)
        return [index for index, item in enumerate(self.items) if item.id in lookup]

    def _apply_sort_mode(self):
        if self.rule.sort_mode == "manual":
            reindex_items(self.items)
            return

        sort_items(self.items, self.rule.sort_mode)

    def _ensure_preview_is_runnable(self):
        if not self.preview_items:
            raise ValueError("Nothing to rename")

        invalid_items = [item for item in self.preview_items if item.status != "ok"]
        if invalid_items:
            raise ValueError("Preview contains invalid items")

    def _load_settings(self):
        payload = self.settings_store.load(default=None)
        if payload:
            self.rule = RenameRule(
                start=payload.get("start", 1),
                width=payload.get("width", 2),
                separator=payload.get("separator", "-"),
                mode=payload.get("mode", "default"),
                template=payload.get("template", "{num}-{name}"),
                strip_prefix=payload.get("strip_prefix", False),
                sort_mode=payload.get("sort_mode", "natural"),
            )

    def _save_settings(self):
        self.settings_store.save(
            {
                "start": self.rule.start,
                "width": self.rule.width,
                "separator": self.rule.separator,
                "mode": self.rule.mode,
                "template": self.rule.template,
                "strip_prefix": self.rule.strip_prefix,
                "sort_mode": self.rule.sort_mode,
            }
        )

    def _move_items_relative(self, moving_ids, target_id, before):
        moving_lookup = set(moving_ids)
        if not moving_lookup or target_id in moving_lookup:
            return

        moving_items = [item for item in self.items if item.id in moving_lookup]
        remaining_items = [item for item in self.items if item.id not in moving_lookup]

        target_index = None
        for index, item in enumerate(remaining_items):
            if item.id == target_id:
                target_index = index
                break

        if target_index is None:
            raise KeyError("Unknown target id: {0}".format(target_id))

        insert_at = target_index if before else target_index + 1
        self.items = remaining_items[:insert_at] + moving_items + remaining_items[insert_at:]
        reindex_items(self.items)
        self.rule.sort_mode = "manual"
        self.refresh_preview()


def build_undo_payload(pairs):
    return {
        "entries": [
            {"old_path": str(source), "new_path": str(target)}
            for source, target in pairs
        ]
    }


def item_from_preview(preview_item, index):
    from core.models import RenameItem

    return RenameItem(
        id=preview_item.id,
        path=preview_item.target_path,
        original_name=preview_item.target_name,
        is_dir=preview_item.is_dir,
        level=preview_item.level,
        order=index,
    )
