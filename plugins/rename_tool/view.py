import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from core.dnd_adapter import normalize_drop_paths
from plugins.rename_tool.tree_view import build_issue_summary, build_tree_rows

try:
    from tkinterdnd2 import DND_FILES
except ImportError:  # pragma: no cover - optional runtime dependency
    DND_FILES = None


FOLDER_ICON = "\U0001F4C1"
FILE_ICON = "\U0001F4C4"


class RenameToolView(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, padding=16)
        self.controller = controller
        self.tree_widget = None
        self.execute_button = None
        self.drop_hint = None
        self.issue_var = tk.StringVar(value="")
        self._drag_item_id = None
        self.status_var = tk.StringVar(value="Ready")
        self.start_var = tk.StringVar(value=str(self.controller.rule.start))
        self.width_var = tk.StringVar(value=str(self.controller.rule.width))
        self.separator_var = tk.StringVar(value=self.controller.rule.separator)
        self.template_var = tk.StringVar(value=self.controller.rule.template)
        self.sort_mode_var = tk.StringVar(value=self.controller.rule.sort_mode)
        self.strip_prefix_var = tk.BooleanVar(value=self.controller.rule.strip_prefix)
        self._build_import_area()
        self._build_rule_panel()
        self._build_result_tree()
        self._build_action_bar()
        self.refresh()

    def refresh(self):
        rows = build_tree_rows(self.controller.preview_items)
        self.tree_widget.delete(*self.tree_widget.get_children())
        parents = {-1: ""}

        for row in rows:
            prefix = FOLDER_ICON if row.icon_kind == "folder" else FILE_ICON
            label = "{0} {1}".format(prefix, row.label)
            status_text = "" if row.status == "ok" else row.status
            parent = parents.get(row.level - 1, "")
            self.tree_widget.insert(
                parent,
                "end",
                iid=row.item_id,
                text=label,
                values=(status_text,),
                open=True,
                tags=(row.status,),
            )
            parents[row.level] = row.item_id

        has_invalid = any(item.status != "ok" for item in self.controller.preview_items)
        if self.execute_button is not None:
            self.execute_button.configure(state="disabled" if has_invalid or not rows else "normal")

        self.issue_var.set(build_issue_summary(self.controller.preview_items))
        self.status_var.set(self.controller.status_message)

    def _build_import_area(self):
        frame = ttk.LabelFrame(self, text="Import")
        frame.pack(fill="x", pady=(0, 12))
        self.drop_hint = ttk.Label(
            frame,
            text="Drop files or folders here, or use the buttons below.",
        )
        self.drop_hint.pack(anchor="w", padx=12, pady=(12, 8))

        button_row = ttk.Frame(frame)
        button_row.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(button_row, text="Import Files", command=self._import_files).pack(side="left")
        ttk.Button(button_row, text="Import Folder", command=self._import_folder).pack(side="left", padx=(8, 0))
        ttk.Button(button_row, text="Clear", command=self._clear_items).pack(side="left", padx=(8, 0))

        if DND_FILES is not None and hasattr(frame, "drop_target_register"):
            frame.drop_target_register(DND_FILES)
            frame.dnd_bind("<<Drop>>", self._handle_drop)
            self.drop_hint.configure(text="Drop files or folders here, or use the buttons below.")
        else:
            self.drop_hint.configure(text="Drag-and-drop becomes available when tkinterdnd2 is installed.")

    def _build_rule_panel(self):
        frame = ttk.LabelFrame(self, text="Rules")
        frame.pack(fill="x", pady=(0, 12))
        form = ttk.Frame(frame)
        form.pack(fill="x", padx=12, pady=12)

        self._grid_labeled_entry(form, 0, "Start", self.start_var)
        self._grid_labeled_entry(form, 1, "Width", self.width_var)
        self._grid_labeled_entry(form, 2, "Separator", self.separator_var)
        self._grid_labeled_entry(form, 3, "Template", self.template_var)

        ttk.Label(form, text="Sort").grid(row=0, column=2, sticky="w", padx=(16, 8))
        sort_box = ttk.Combobox(
            form,
            textvariable=self.sort_mode_var,
            state="readonly",
            values=("natural", "import", "modified", "manual"),
            width=14,
        )
        sort_box.grid(row=0, column=3, sticky="ew")

        ttk.Checkbutton(
            form,
            text="Remove numeric prefix",
            variable=self.strip_prefix_var,
        ).grid(row=1, column=2, columnspan=2, sticky="w", padx=(16, 0))

        ttk.Button(form, text="Apply Rules", command=self._apply_rules).grid(
            row=3,
            column=2,
            columnspan=2,
            sticky="e",
            pady=(12, 0),
        )
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

    def _build_result_tree(self):
        frame = ttk.LabelFrame(self, text="Result Preview")
        frame.pack(fill="both", expand=True, pady=(0, 12))
        issue_label = ttk.Label(frame, textvariable=self.issue_var, foreground="#b91c1c")
        issue_label.pack(fill="x", padx=12, pady=(12, 0))
        self.tree_widget = ttk.Treeview(frame, columns=("status",), show="tree headings", selectmode="extended")
        self.tree_widget.heading("#0", text="Result")
        self.tree_widget.heading("status", text="Status")
        self.tree_widget.column("#0", width=520, stretch=True)
        self.tree_widget.column("status", width=120, stretch=False, anchor="center")
        self.tree_widget.tag_configure("conflict", foreground="#991b1b", background="#fee2e2")
        self.tree_widget.tag_configure("invalid", foreground="#991b1b", background="#fee2e2")
        self.tree_widget.pack(fill="both", expand=True, padx=12, pady=12)
        self.tree_widget.bind("<ButtonPress-1>", self._begin_drag)
        self.tree_widget.bind("<ButtonRelease-1>", self._complete_drag)

    def _build_action_bar(self):
        frame = ttk.Frame(self)
        frame.pack(fill="x")
        ttk.Label(frame, textvariable=self.status_var).pack(side="left")
        ttk.Button(frame, text="Undo Last", command=self._undo_last_batch).pack(side="right")
        self.execute_button = ttk.Button(frame, text="Execute Rename", command=self._execute)
        self.execute_button.pack(side="right", padx=(0, 8))
        ttk.Button(frame, text="Outdent", command=self._outdent_selected).pack(side="right", padx=(0, 8))
        ttk.Button(frame, text="Indent", command=self._indent_selected).pack(side="right", padx=(0, 8))
        ttk.Button(frame, text="Down", command=self._move_down_selected).pack(side="right", padx=(0, 8))
        ttk.Button(frame, text="Up", command=self._move_up_selected).pack(side="right", padx=(0, 8))

    def _grid_labeled_entry(self, parent, row, label, variable):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=4)

    def _import_files(self):
        selections = filedialog.askopenfilenames(parent=self)
        if selections:
            self.controller.import_paths([Path(selection) for selection in selections])
            self.refresh()

    def _import_folder(self):
        selection = filedialog.askdirectory(parent=self)
        if selection:
            self.controller.import_paths([Path(selection)])
            self.refresh()

    def _clear_items(self):
        self.controller.clear_items()
        self.refresh()

    def _apply_rules(self):
        template = self.template_var.get().strip() or "{num}-{name}"
        mode = "custom" if template != "{num}-{name}" else "default"
        self.controller.update_rule(
            start=int(self.start_var.get() or "1"),
            width=int(self.width_var.get() or "2"),
            separator=self.separator_var.get(),
            template=template,
            strip_prefix=self.strip_prefix_var.get(),
            sort_mode=self.sort_mode_var.get(),
            mode=mode,
        )
        self.refresh()

    def _selected_item_id(self):
        selection = self.tree_widget.selection()
        return selection[0] if selection else None

    def _selected_item_ids(self):
        return list(self.tree_widget.selection())

    def _move_up_selected(self):
        item_ids = self._selected_item_ids()
        if item_ids:
            self.controller.move_items_up(item_ids)
            self.refresh()

    def _move_down_selected(self):
        item_ids = self._selected_item_ids()
        if item_ids:
            self.controller.move_items_down(item_ids)
            self.refresh()

    def _indent_selected(self):
        item_ids = self._selected_item_ids()
        if item_ids:
            self.controller.indent_items(item_ids)
            self.refresh()

    def _outdent_selected(self):
        item_ids = self._selected_item_ids()
        if item_ids:
            self.controller.outdent_items(item_ids)
            self.refresh()

    def _execute(self):
        self.controller.execute()
        self.refresh()

    def _undo_last_batch(self):
        self.controller.undo_last_batch()
        self.refresh()

    def _handle_drop(self, event):
        paths = [Path(path) for path in normalize_drop_paths(event.data)]
        self.controller.import_paths(paths)
        self.refresh()

    def _begin_drag(self, event):
        self._drag_item_id = self.tree_widget.identify_row(event.y)

    def _complete_drag(self, event):
        if not self._drag_item_id:
            return

        target_id = self.tree_widget.identify_row(event.y)
        moving_ids = self._selected_item_ids()

        if not target_id or not moving_ids or target_id in moving_ids:
            self._drag_item_id = None
            return

        bbox = self.tree_widget.bbox(target_id)
        drop_before = True
        if bbox:
            midpoint = bbox[1] + bbox[3] / 2
            drop_before = event.y < midpoint

        if drop_before:
            self.controller.move_items_before(moving_ids, target_id)
        else:
            self.controller.move_items_after(moving_ids, target_id)

        self._drag_item_id = None
        self.refresh()
