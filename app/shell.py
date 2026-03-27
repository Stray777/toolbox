import tkinter as tk
from pathlib import Path
from tkinter import ttk

from core.settings_store import JsonSettingsStore
from core.undo_store import FileUndoStore
from plugins.rename_tool.controller import RenameController
from plugins.rename_tool.view import RenameToolView

try:
    from tkinterdnd2 import TkinterDnD
except ImportError:  # pragma: no cover - optional runtime dependency
    TkinterDnD = None


class ToolboxShell:
    def __init__(self, registry):
        self.registry = list(registry)
        self.active_plugin_id = self.registry[0].plugin_id if self.registry else None
        self.root = None
        self._workspace = None
        self._view = None

    def mainloop(self):
        self._ensure_root()
        self.root.mainloop()

    def _ensure_root(self):
        if self.root is not None:
            return

        if TkinterDnD is not None:
            self.root = TkinterDnD.Tk()
        else:
            self.root = tk.Tk()
        self.root.title("Toolbox")
        self.root.geometry("1024x720")
        self.root.minsize(900, 600)

        container = ttk.Frame(self.root, padding=16)
        container.pack(fill="both", expand=True)

        nav = ttk.Frame(container)
        nav.pack(side="left", fill="y", padx=(0, 16))

        self._workspace = ttk.Frame(container)
        self._workspace.pack(side="left", fill="both", expand=True)

        for plugin in self.registry:
            ttk.Button(
                nav,
                text=plugin.title,
                command=lambda plugin_id=plugin.plugin_id: self.select_plugin(plugin_id),
            ).pack(fill="x", pady=(0, 8))

        if self.active_plugin_id:
            self.select_plugin(self.active_plugin_id)

    def select_plugin(self, plugin_id):
        self.active_plugin_id = plugin_id

        if self._workspace is None:
            return

        for child in self._workspace.winfo_children():
            child.destroy()

        if plugin_id == "rename_tool":
            base_dir = Path.cwd() / ".toolbox_data"
            controller = RenameController(
                settings_store=JsonSettingsStore(base_dir / "settings.json"),
                undo_store=FileUndoStore(base_dir / "undo.json"),
            )
            self._view = RenameToolView(self._workspace, controller)
            self._view.pack(fill="both", expand=True)
            self._view.refresh()


def build_shell(registry):
    return ToolboxShell(registry)
