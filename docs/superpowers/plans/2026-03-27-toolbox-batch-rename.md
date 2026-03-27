# Toolbox Batch Rename Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a cross-platform Tkinter toolbox with a plugin shell and a first batch-rename tool that supports tree-based numbered previews, safe execution, and one-step undo.

**Architecture:** The app uses a small internal plugin registry so the shell can host multiple tools without a dynamic plugin system. The rename feature is split into testable core services for sorting, preview generation, validation, execution, and undo, then wired into a thin controller and a Tkinter view. File-system writes stay inside the rename engine so UI code remains state-focused and platform checks stay centralized.

**Tech Stack:** Python 3.11+, `tkinter`, `tkinterdnd2`, `pathlib`, `dataclasses`, `json`, `pytest`

---

## Preconditions

- The approved spec is [2026-03-27-toolbox-rename-design.md](/Users/fengchuangchuang/Documents/CodexProjects/toolbox/docs/superpowers/specs/2026-03-27-toolbox-rename-design.md:1).
- Use `@superpowers:test-driven-development` for every implementation task.
- Use `@superpowers:verification-before-completion` before claiming the app is finished.
- The current workspace is not a git repository. Before the first commit step, initialize one with `git init` or adapt the commit steps to the real repo you choose to use.

## File Map

- `pyproject.toml`: project metadata and pytest configuration
- `requirements.txt`: runtime dependencies
- `requirements-dev.txt`: test-only dependencies
- `.gitignore`: Python cache, virtualenv, OS noise, persisted local app data
- `app/main.py`: application entry point
- `app/shell.py`: root Tkinter shell and plugin switching
- `app/plugin_registry.py`: internal registry for built-in tools
- `core/models.py`: shared dataclasses and enums
- `core/natural_sort.py`: natural sort key generation
- `core/rename_engine.py`: preview generation, validation, safe rename execution, undo execution
- `core/settings_store.py`: last-used rule persistence
- `core/undo_store.py`: latest undo batch persistence
- `core/dnd_adapter.py`: drag-and-drop payload normalization
- `plugins/rename_tool/controller.py`: state transitions and action orchestration
- `plugins/rename_tool/actions.py`: controller-level action helpers
- `plugins/rename_tool/tree_view.py`: result-only tree preview rendering helpers
- `plugins/rename_tool/view.py`: Tkinter widgets for the rename tool
- `tests/test_plugin_registry.py`: plugin registry coverage
- `tests/test_natural_sort.py`: natural sort coverage
- `tests/test_rename_engine.py`: preview, numbering, validation coverage
- `tests/test_rename_flow.py`: file-system integration coverage
- `tests/test_undo_store.py`: undo persistence coverage
- `tests/test_rename_controller.py`: controller behavior coverage
- `tests/test_tree_view.py`: result-only tree row rendering coverage
- `tests/test_dnd_adapter.py`: drag payload normalization coverage
- `tests/test_app_shell.py`: shell bootstrap coverage

### Task 1: Bootstrap The Project Shell

**Files:**
- Create: `.gitignore`
- Create: `pyproject.toml`
- Create: `requirements.txt`
- Create: `requirements-dev.txt`
- Create: `app/__init__.py`
- Create: `app/plugin_registry.py`
- Create: `plugins/__init__.py`
- Create: `plugins/rename_tool/__init__.py`
- Create: `tests/test_plugin_registry.py`

- [ ] **Step 1: Write the failing registry test**

```python
from app.plugin_registry import build_default_registry


def test_default_registry_exposes_batch_rename_plugin():
    registry = build_default_registry()

    assert [plugin.plugin_id for plugin in registry] == ["rename_tool"]
    assert registry[0].title == "Batch Rename"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_plugin_registry.py::test_default_registry_exposes_batch_rename_plugin -v`
Expected: FAIL with `ModuleNotFoundError` or import failure because the project files do not exist yet.

- [ ] **Step 3: Write the minimal registry and project config**

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class PluginSpec:
    plugin_id: str
    title: str


def build_default_registry() -> list[PluginSpec]:
    return [PluginSpec(plugin_id="rename_tool", title="Batch Rename")]
```

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
```

```text
tkinterdnd2>=0.4.0
```

- [ ] **Step 4: Run the targeted test to verify it passes**

Run: `pytest tests/test_plugin_registry.py::test_default_registry_exposes_batch_rename_plugin -v`
Expected: PASS

- [ ] **Step 5: Commit the scaffold**

Run:

```bash
git init
git add .gitignore pyproject.toml requirements.txt requirements-dev.txt app/__init__.py app/plugin_registry.py plugins/__init__.py plugins/rename_tool/__init__.py tests/test_plugin_registry.py
git commit -m "chore: scaffold toolbox project"
```

Expected: one initial commit containing the project skeleton.

### Task 2: Build Models, Natural Sort, And Numbered Preview Generation

**Files:**
- Create: `core/__init__.py`
- Create: `core/models.py`
- Create: `core/natural_sort.py`
- Create: `core/rename_engine.py`
- Create: `tests/test_natural_sort.py`
- Create: `tests/test_rename_engine.py`

- [ ] **Step 1: Write the failing natural sort test**

```python
from core.natural_sort import natural_sort_key


def test_natural_sort_orders_numeric_suffixes_like_people_expect():
    names = ["10-file", "2-file", "1-file"]

    assert sorted(names, key=natural_sort_key) == ["1-file", "2-file", "10-file"]
```

- [ ] **Step 2: Run the natural sort test to verify it fails**

Run: `pytest tests/test_natural_sort.py::test_natural_sort_orders_numeric_suffixes_like_people_expect -v`
Expected: FAIL with `ModuleNotFoundError` for `core.natural_sort`.

- [ ] **Step 3: Implement the natural sort helper**

```python
import re


_split_pattern = re.compile(r"(\d+)")


def natural_sort_key(value: str) -> list[object]:
    parts = _split_pattern.split(value.casefold())
    return [int(part) if part.isdigit() else part for part in parts]
```

- [ ] **Step 4: Re-run the natural sort test**

Run: `pytest tests/test_natural_sort.py::test_natural_sort_orders_numeric_suffixes_like_people_expect -v`
Expected: PASS

- [ ] **Step 5: Write the failing preview-generation tests**

```python
from pathlib import Path

from core.models import RenameItem, RenameRule
from core.rename_engine import build_preview


def test_build_preview_generates_nested_numbering(tmp_path: Path):
    items = [
        RenameItem(id="1", path=tmp_path / "chapter", original_name="chapter", is_dir=True, level=0, order=0),
        RenameItem(id="2", path=tmp_path / "image_a.png", original_name="image_a.png", is_dir=False, level=1, order=1),
        RenameItem(id="3", path=tmp_path / "image_b.png", original_name="image_b.png", is_dir=False, level=1, order=2),
    ]
    rule = RenameRule(start=1, width=2, separator="-", mode="default", template="{num}-{name}", strip_prefix=False, sort_mode="manual")

    preview = build_preview(items, rule)

    assert [item.target_name for item in preview] == [
        "01-chapter",
        "01-01-image_a.png",
        "01-02-image_b.png",
    ]
```

- [ ] **Step 6: Run the preview test to verify it fails**

Run: `pytest tests/test_rename_engine.py::test_build_preview_generates_nested_numbering -v`
Expected: FAIL because `RenameItem`, `RenameRule`, or `build_preview` is not implemented yet.

- [ ] **Step 7: Implement the models and minimal preview engine**

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class RenameItem:
    id: str
    path: Path
    original_name: str
    is_dir: bool
    level: int
    order: int


@dataclass(slots=True)
class RenameRule:
    start: int
    width: int
    separator: str
    mode: str
    template: str
    strip_prefix: bool
    sort_mode: str
```

```python
def build_preview(items: list[RenameItem], rule: RenameRule) -> list[PreviewItem]:
    sibling_counters: list[int] = []
    preview: list[PreviewItem] = []
    for item in sorted(items, key=lambda current: current.order):
        while len(sibling_counters) <= item.level:
            sibling_counters.append(rule.start - 1)
        sibling_counters[item.level] += 1
        sibling_counters[item.level + 1 :] = []
        segments = [str(value).zfill(rule.width) for value in sibling_counters]
        number = rule.separator.join(segments)
        target_name = rule.template.format(num=number, name=item.original_name)
        preview.append(PreviewItem.from_source(item, target_name))
    return preview
```

- [ ] **Step 8: Run the targeted engine tests**

Run: `pytest tests/test_natural_sort.py tests/test_rename_engine.py -v`
Expected: PASS

- [ ] **Step 9: Commit the core preview logic**

Run:

```bash
git add core/__init__.py core/models.py core/natural_sort.py core/rename_engine.py tests/test_natural_sort.py tests/test_rename_engine.py
git commit -m "feat: add preview generation and natural sort"
```

Expected: commit recorded with core model and preview logic.

### Task 3: Add Validation And Safe Two-Phase Rename Execution

**Files:**
- Modify: `core/rename_engine.py`
- Create: `tests/test_rename_flow.py`

- [ ] **Step 1: Write the failing validation test**

```python
from pathlib import Path

from core.models import RenameItem, RenameRule
from core.rename_engine import build_preview


def test_build_preview_marks_duplicate_targets_as_conflicts(tmp_path: Path):
    items = [
        RenameItem(id="1", path=tmp_path / "a.txt", original_name="same.txt", is_dir=False, level=0, order=0),
        RenameItem(id="2", path=tmp_path / "b.txt", original_name="same.txt", is_dir=False, level=0, order=1),
    ]
    rule = RenameRule(start=1, width=0, separator="", mode="custom", template="{name}", strip_prefix=False, sort_mode="manual")

    preview = build_preview(items, rule)

    assert [item.status for item in preview] == ["conflict", "conflict"]
```

- [ ] **Step 2: Run the validation test to verify it fails**

Run: `pytest tests/test_rename_engine.py::test_build_preview_marks_duplicate_targets_as_conflicts -v`
Expected: FAIL because duplicate validation has not been added yet.

- [ ] **Step 3: Extend preview generation with validation**

```python
def _mark_duplicate_targets(preview: list[PreviewItem]) -> None:
    grouped: dict[Path, list[PreviewItem]] = {}
    for item in preview:
        grouped.setdefault(item.target_path, []).append(item)
    for duplicates in grouped.values():
        if len(duplicates) > 1:
            for item in duplicates:
                item.status = "conflict"
                item.message = "Duplicate target path"
```

- [ ] **Step 4: Re-run the validation test**

Run: `pytest tests/test_rename_engine.py::test_build_preview_marks_duplicate_targets_as_conflicts -v`
Expected: PASS

- [ ] **Step 5: Write the failing safe-swap integration test**

```python
from pathlib import Path

from core.rename_engine import execute_rename_batch


def test_execute_rename_batch_uses_temporary_names_for_swaps(tmp_path: Path):
    left = tmp_path / "a.txt"
    right = tmp_path / "b.txt"
    left.write_text("left", encoding="utf-8")
    right.write_text("right", encoding="utf-8")

    execute_rename_batch(
        [
            (left, tmp_path / "b.txt"),
            (right, tmp_path / "a.txt"),
        ]
    )

    assert (tmp_path / "a.txt").read_text(encoding="utf-8") == "right"
    assert (tmp_path / "b.txt").read_text(encoding="utf-8") == "left"
```

- [ ] **Step 6: Run the swap test to verify it fails**

Run: `pytest tests/test_rename_flow.py::test_execute_rename_batch_uses_temporary_names_for_swaps -v`
Expected: FAIL because `execute_rename_batch` does not exist or collides on rename.

- [ ] **Step 7: Implement the two-phase executor**

```python
from uuid import uuid4


def execute_rename_batch(pairs: list[tuple[Path, Path]]) -> list[tuple[Path, Path]]:
    staged: list[tuple[Path, Path]] = []
    for source, _target in pairs:
        temp_path = source.with_name(f".toolbox-tmp-{uuid4().hex}{source.suffix}")
        source.rename(temp_path)
        staged.append((source, temp_path))
    temp_lookup = {source: temp for source, temp in staged}
    for source, target in pairs:
        temp_lookup[source].rename(target)
    return pairs
```

- [ ] **Step 8: Run the engine integration tests**

Run: `pytest tests/test_rename_engine.py tests/test_rename_flow.py -v`
Expected: PASS

- [ ] **Step 9: Commit the validation and execution logic**

Run:

```bash
git add core/rename_engine.py tests/test_rename_engine.py tests/test_rename_flow.py
git commit -m "feat: add validation and safe rename execution"
```

Expected: commit recorded with duplicate detection and two-phase rename support.

### Task 4: Persist Undo And Settings

**Files:**
- Create: `core/settings_store.py`
- Create: `core/undo_store.py`
- Create: `tests/test_undo_store.py`
- Modify: `core/rename_engine.py`

- [ ] **Step 1: Write the failing undo-store test**

```python
from pathlib import Path

from core.undo_store import FileUndoStore


def test_file_undo_store_round_trips_latest_batch(tmp_path: Path):
    store = FileUndoStore(tmp_path / "undo.json")
    payload = {
        "timestamp": "2026-03-27T10:00:00",
        "entries": [{"old_path": "/tmp/a.txt", "new_path": "/tmp/b.txt"}],
    }

    store.save(payload)

    assert store.load() == payload
```

- [ ] **Step 2: Run the undo-store test to verify it fails**

Run: `pytest tests/test_undo_store.py::test_file_undo_store_round_trips_latest_batch -v`
Expected: FAIL because `FileUndoStore` does not exist yet.

- [ ] **Step 3: Implement the JSON-backed persistence helpers**

```python
import json


class FileUndoStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def save(self, payload: dict[str, object]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> dict[str, object] | None:
        if not self.path.exists():
            return None
        return json.loads(self.path.read_text(encoding="utf-8"))
```

- [ ] **Step 4: Re-run the undo-store test**

Run: `pytest tests/test_undo_store.py::test_file_undo_store_round_trips_latest_batch -v`
Expected: PASS

- [ ] **Step 5: Write the failing undo-execution test**

```python
from pathlib import Path

from core.rename_engine import execute_rename_batch, undo_rename_batch


def test_undo_rename_batch_restores_latest_successful_batch(tmp_path: Path):
    source = tmp_path / "chapter.txt"
    source.write_text("content", encoding="utf-8")

    pairs = [(source, tmp_path / "01-chapter.txt")]
    execute_rename_batch(pairs)
    undo_rename_batch([(tmp_path / "chapter.txt", tmp_path / "01-chapter.txt")])

    assert source.exists()
```

- [ ] **Step 6: Run the undo-execution test to verify it fails**

Run: `pytest tests/test_rename_flow.py::test_undo_rename_batch_restores_latest_successful_batch -v`
Expected: FAIL because `undo_rename_batch` is not implemented yet.

- [ ] **Step 7: Implement reverse execution and persisted latest batch**

```python
def undo_rename_batch(entries: list[tuple[Path, Path]]) -> list[tuple[Path, Path]]:
    reversed_pairs = [(new_path, old_path) for old_path, new_path in entries if new_path.exists()]
    return execute_rename_batch(reversed_pairs)
```

- [ ] **Step 8: Run the persistence and undo tests**

Run: `pytest tests/test_undo_store.py tests/test_rename_flow.py -v`
Expected: PASS

- [ ] **Step 9: Commit undo persistence**

Run:

```bash
git add core/settings_store.py core/undo_store.py core/rename_engine.py tests/test_undo_store.py tests/test_rename_flow.py
git commit -m "feat: add settings and undo persistence"
```

Expected: commit recorded with latest-batch undo support.

### Task 5: Implement The Rename Controller

**Files:**
- Create: `plugins/rename_tool/actions.py`
- Create: `plugins/rename_tool/controller.py`
- Create: `tests/test_rename_controller.py`
- Modify: `core/models.py`

- [ ] **Step 1: Write the failing controller import-and-sort test**

```python
from pathlib import Path

from plugins.rename_tool.controller import RenameController


def test_controller_imports_items_and_generates_preview(tmp_path: Path):
    controller = RenameController()
    paths = [tmp_path / "10-file.txt", tmp_path / "2-file.txt"]
    for path in paths:
        path.write_text(path.name, encoding="utf-8")

    controller.import_paths(paths)

    assert [item.target_name for item in controller.preview_items] == [
        "01-2-file.txt",
        "02-10-file.txt",
    ]
```

- [ ] **Step 2: Run the controller test to verify it fails**

Run: `pytest tests/test_rename_controller.py::test_controller_imports_items_and_generates_preview -v`
Expected: FAIL because `RenameController` does not exist yet.

- [ ] **Step 3: Implement controller state and preview refresh**

```python
class RenameController:
    def __init__(self) -> None:
        self.items: list[RenameItem] = []
        self.rule = RenameRule.default()
        self.preview_items: list[PreviewItem] = []

    def import_paths(self, paths: list[Path]) -> None:
        self.items = build_items_from_paths(paths, self.rule.sort_mode)
        self.refresh_preview()

    def refresh_preview(self) -> None:
        self.preview_items = build_preview(self.items, self.rule)
```

- [ ] **Step 4: Re-run the controller import-and-sort test**

Run: `pytest tests/test_rename_controller.py::test_controller_imports_items_and_generates_preview -v`
Expected: PASS

- [ ] **Step 5: Write the failing hierarchy-editing test**

```python
def test_controller_indent_updates_nested_numbering(tmp_path: Path):
    controller = RenameController()
    paths = [tmp_path / "chapter", tmp_path / "image.png"]
    paths[0].mkdir()
    paths[1].write_text("img", encoding="utf-8")

    controller.import_paths(paths)
    controller.indent_item("2")

    assert [item.target_name for item in controller.preview_items] == [
        "01-chapter",
        "01-01-image.png",
    ]
```

- [ ] **Step 6: Run the hierarchy-editing test to verify it fails**

Run: `pytest tests/test_rename_controller.py::test_controller_indent_updates_nested_numbering -v`
Expected: FAIL because indent/outdent behavior is not implemented yet.

- [ ] **Step 7: Implement move and indent actions**

```python
def indent_item(self, item_id: str) -> None:
    item = self._get_item(item_id)
    item.level += 1
    self.refresh_preview()

def move_item_up(self, item_id: str) -> None:
    index = self._index_for(item_id)
    if index > 0:
        self.items[index - 1], self.items[index] = self.items[index], self.items[index - 1]
        self._reindex_orders()
        self.refresh_preview()
```

- [ ] **Step 8: Run the controller test file**

Run: `pytest tests/test_rename_controller.py -v`
Expected: PASS

- [ ] **Step 9: Commit the controller**

Run:

```bash
git add plugins/rename_tool/actions.py plugins/rename_tool/controller.py core/models.py tests/test_rename_controller.py
git commit -m "feat: add rename controller"
```

Expected: commit recorded with state transitions for import, order, and hierarchy edits.

### Task 6: Render The Result-Only Tree Preview

**Files:**
- Create: `plugins/rename_tool/tree_view.py`
- Create: `plugins/rename_tool/view.py`
- Create: `tests/test_tree_view.py`

- [ ] **Step 1: Write the failing tree-row rendering test**

```python
from core.models import PreviewItem
from plugins.rename_tool.tree_view import build_tree_rows


def test_build_tree_rows_exposes_only_final_name_and_icon_kind():
    preview = [
        PreviewItem(id="1", source_path="/tmp/chapter", target_name="01-chapter", target_path="/tmp/01-chapter", is_dir=True, level=0, status="ok", message=""),
        PreviewItem(id="2", source_path="/tmp/image.png", target_name="01-01-image.png", target_path="/tmp/01-01-image.png", is_dir=False, level=1, status="ok", message=""),
    ]

    rows = build_tree_rows(preview)

    assert rows[0].label == "01-chapter"
    assert rows[0].icon_kind == "folder"
    assert rows[1].label == "01-01-image.png"
    assert not hasattr(rows[0], "original_name")
```

- [ ] **Step 2: Run the tree-row test to verify it fails**

Run: `pytest tests/test_tree_view.py::test_build_tree_rows_exposes_only_final_name_and_icon_kind -v`
Expected: FAIL because `build_tree_rows` does not exist yet.

- [ ] **Step 3: Implement the tree-row adapter**

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class TreeRow:
    item_id: str
    label: str
    icon_kind: str
    level: int
    status: str


def build_tree_rows(preview_items: list[PreviewItem]) -> list[TreeRow]:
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
```

- [ ] **Step 4: Re-run the tree-row test**

Run: `pytest tests/test_tree_view.py::test_build_tree_rows_exposes_only_final_name_and_icon_kind -v`
Expected: PASS

- [ ] **Step 5: Implement the Tkinter rename view**

```python
class RenameToolView(ttk.Frame):
    def __init__(self, master: tk.Misc, controller: RenameController) -> None:
        super().__init__(master)
        self.controller = controller
        self._build_import_area()
        self._build_rule_panel()
        self._build_result_tree()
        self._build_action_bar()
```

- [ ] **Step 6: Run the tree-view tests plus a lightweight import smoke test**

Run: `pytest tests/test_tree_view.py tests/test_rename_controller.py -v`
Expected: PASS

- [ ] **Step 7: Commit the view layer**

Run:

```bash
git add plugins/rename_tool/tree_view.py plugins/rename_tool/view.py tests/test_tree_view.py
git commit -m "feat: add result-only tree preview"
```

Expected: commit recorded with the tree preview renderer and Tkinter widget layout.

### Task 7: Wire Drag-And-Drop And The Application Shell

**Files:**
- Create: `core/dnd_adapter.py`
- Create: `app/shell.py`
- Create: `app/main.py`
- Create: `tests/test_dnd_adapter.py`
- Create: `tests/test_app_shell.py`
- Modify: `app/plugin_registry.py`

- [ ] **Step 1: Write the failing DnD normalization test**

```python
from core.dnd_adapter import normalize_drop_paths


def test_normalize_drop_paths_handles_braced_tk_payload():
    payload = "{/tmp/one file.txt} {/tmp/two.txt}"

    assert normalize_drop_paths(payload) == ["/tmp/one file.txt", "/tmp/two.txt"]
```

- [ ] **Step 2: Run the DnD test to verify it fails**

Run: `pytest tests/test_dnd_adapter.py::test_normalize_drop_paths_handles_braced_tk_payload -v`
Expected: FAIL because `normalize_drop_paths` does not exist yet.

- [ ] **Step 3: Implement the payload normalizer**

```python
import shlex


def normalize_drop_paths(payload: str) -> list[str]:
    cleaned = payload.replace("{", '"').replace("}", '"')
    return [part for part in shlex.split(cleaned) if part]
```

- [ ] **Step 4: Re-run the DnD test**

Run: `pytest tests/test_dnd_adapter.py::test_normalize_drop_paths_handles_braced_tk_payload -v`
Expected: PASS

- [ ] **Step 5: Write the failing shell bootstrap test**

```python
from app.shell import build_shell
from app.plugin_registry import build_default_registry


def test_build_shell_accepts_registry_and_selects_first_plugin():
    shell = build_shell(build_default_registry())

    assert shell.active_plugin_id == "rename_tool"
```

- [ ] **Step 6: Run the shell test to verify it fails**

Run: `pytest tests/test_app_shell.py::test_build_shell_accepts_registry_and_selects_first_plugin -v`
Expected: FAIL because `build_shell` does not exist yet.

- [ ] **Step 7: Implement the shell and entry point**

```python
def main() -> None:
    registry = build_default_registry()
    shell = build_shell(registry)
    shell.mainloop()


if __name__ == "__main__":
    main()
```

- [ ] **Step 8: Run the targeted test suite and a manual smoke check**

Run: `pytest tests/test_plugin_registry.py tests/test_dnd_adapter.py tests/test_app_shell.py tests/test_rename_controller.py tests/test_tree_view.py -v`
Expected: PASS

Run: `python -m app.main`
Expected: the toolbox window opens with the Batch Rename tool selected by default.

- [ ] **Step 9: Commit the shell integration**

Run:

```bash
git add core/dnd_adapter.py app/shell.py app/main.py app/plugin_registry.py tests/test_dnd_adapter.py tests/test_app_shell.py
git commit -m "feat: wire app shell and drag-and-drop"
```

Expected: commit recorded with the runnable shell and normalized drag-and-drop import path handling.

### Task 8: Add End-To-End Verification And Usage Notes

**Files:**
- Create: `README.md`
- Modify: `tests/test_rename_flow.py`
- Modify: `requirements-dev.txt`

- [ ] **Step 1: Write the failing end-to-end controller flow test**

```python
from pathlib import Path

from plugins.rename_tool.controller import RenameController


def test_controller_execute_and_undo_round_trip(tmp_path: Path):
    source = tmp_path / "cover.png"
    source.write_text("cover", encoding="utf-8")
    controller = RenameController()

    controller.import_paths([source])
    controller.execute()
    assert (tmp_path / "01-cover.png").exists()

    controller.undo_last_batch()
    assert source.exists()
```

- [ ] **Step 2: Run the end-to-end test to verify it fails**

Run: `pytest tests/test_rename_flow.py::test_controller_execute_and_undo_round_trip -v`
Expected: FAIL because controller execution and undo wiring is incomplete.

- [ ] **Step 3: Implement the remaining controller glue and persistence wiring**

```python
def execute(self) -> None:
    self._ensure_preview_is_runnable()
    pairs = [(item.source_path, item.target_path) for item in self.preview_items]
    execute_rename_batch(pairs)
    self.undo_store.save(build_undo_payload(pairs))

def undo_last_batch(self) -> None:
    payload = self.undo_store.load()
    if payload:
        undo_rename_batch(payload_to_pairs(payload))
```

- [ ] **Step 4: Run the full automated test suite**

Run: `pytest -v`
Expected: PASS with all unit and integration tests green.

- [ ] **Step 5: Write concise usage notes**

````markdown
# Toolbox

## Run

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m app.main
```

## Test

```bash
pytest -v
```
````

- [ ] **Step 6: Commit the verified MVP**

Run:

```bash
git add README.md plugins/rename_tool/controller.py tests/test_rename_flow.py requirements-dev.txt
git commit -m "feat: complete batch rename MVP"
```

Expected: final implementation commit with end-to-end execution, undo wiring, and run instructions.

## Verification Checklist

- `pytest -v` passes on the implementation machine.
- Manual smoke test confirms the Tkinter window opens on the target OS.
- Dragging files and folders into the import area produces result-only preview rows.
- Reordering and indent/outdent regenerate nested numbering immediately.
- Conflicts disable execution and surface a readable reason.
- Executing a rename and undoing the latest batch both succeed on real files in a temporary folder.

## Notes For The Implementer

- Keep all file-system mutation inside `core/rename_engine.py`. Do not let the UI rename files directly.
- Keep preview rows result-only. The original name must not be rendered in the tree widget.
- Hierarchy affects numbering only. It must never move files into physical folders.
- Use internal plugin registration only. Do not add dynamic plugin discovery in V1.
- If Tkinter widget testing becomes brittle, move display formatting into pure helper functions and test those instead of the widgets themselves.
