from core.models import RenameRule
from core.rename_engine import build_preview
from plugins.rename_tool.actions import build_items_from_paths


class RenameController:
    def __init__(self):
        self.items = []
        self.rule = RenameRule.default()
        self.preview_items = []

    def import_paths(self, paths):
        self.items = build_items_from_paths(paths, self.rule.sort_mode)
        self.refresh_preview()

    def refresh_preview(self):
        self.preview_items = build_preview(self.items, self.rule)

    def indent_item(self, item_id):
        item = self._get_item(item_id)
        item.level += 1
        self.refresh_preview()

    def _get_item(self, item_id):
        for item in self.items:
            if item.id == item_id:
                return item
        raise KeyError("Unknown item id: {0}".format(item_id))
