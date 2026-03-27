import tkinter as tk
from tkinter import ttk

from plugins.rename_tool.tree_view import build_tree_rows


class RenameToolView(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, padding=16)
        self.controller = controller
        self.tree_widget = None
        self.status_var = tk.StringVar(value="Ready")
        self._build_import_area()
        self._build_rule_panel()
        self._build_result_tree()
        self._build_action_bar()

    def refresh(self):
        rows = build_tree_rows(self.controller.preview_items)
        self.tree_widget.delete(*self.tree_widget.get_children())

        for row in rows:
            prefix = "[DIR]" if row.icon_kind == "folder" else "[FILE]"
            label = "{0} {1}".format(prefix, row.label)
            self.tree_widget.insert("", "end", iid=row.item_id, text=label, open=True)

    def _build_import_area(self):
        frame = ttk.LabelFrame(self, text="Import")
        frame.pack(fill="x", pady=(0, 12))
        ttk.Label(frame, text="Drop files or folders here, or use the import actions.").pack(
            anchor="w", padx=12, pady=12
        )

    def _build_rule_panel(self):
        frame = ttk.LabelFrame(self, text="Rules")
        frame.pack(fill="x", pady=(0, 12))
        ttk.Label(frame, text="Numbering and rename options will appear here.").pack(
            anchor="w", padx=12, pady=12
        )

    def _build_result_tree(self):
        frame = ttk.LabelFrame(self, text="Result Preview")
        frame.pack(fill="both", expand=True, pady=(0, 12))
        self.tree_widget = ttk.Treeview(frame, show="tree")
        self.tree_widget.pack(fill="both", expand=True, padx=12, pady=12)

    def _build_action_bar(self):
        frame = ttk.Frame(self)
        frame.pack(fill="x")
        ttk.Label(frame, textvariable=self.status_var).pack(side="left")
        ttk.Button(frame, text="Refresh", command=self.refresh).pack(side="right")
