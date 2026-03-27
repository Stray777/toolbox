# Toolbox Batch Rename Design

## Summary

This document defines the first version of a cross-platform desktop toolbox built with Python and Tkinter. The first tool is a batch rename plugin focused on ordered renaming for files and folders on macOS and Windows.

The product direction is a lightweight plugin-style toolbox:

- one main application shell
- one plugin per tool
- shared core services for drag-and-drop, preview generation, rename execution, and undo

The first release prioritizes safety and predictability:

- preview before execution
- tree-based result preview
- manual reorder support
- nested numbering support
- one-click undo for the most recent batch rename

## Product Goals

- Run on both macOS and Windows.
- Use Python with Tkinter as the desktop UI base.
- Support batch import of files and folders.
- Support drag-and-drop import through `tkinterdnd2`.
- Support ordered renaming such as `01-`, `02-`, `03-`.
- Support nested numbering such as `03-01-`, `03-02-`.
- Support manual drag reorder and manual hierarchy adjustment.
- Show a safe preview before touching the file system.
- Support removing prefixes before generating final names.
- Support custom numbering settings and custom rename templates.
- Support undo of the most recent successful batch rename.

## Non-Goals For V1

- multi-step rename workflows
- multiple undo history entries
- cloud sync
- plugin marketplace or hot-loaded external plugins
- advanced rule scripting
- full UI automation test coverage

## Target Users

This tool is intended for users who repeatedly rename image sets, document sets, folders, chapter structures, or project assets where order and hierarchy matter more than raw file metadata.

The primary use case is:

1. import a mixed list of files and folders
2. sort or manually reorder them
3. adjust hierarchy with indent and outdent
4. generate numbered final names
5. inspect the final result tree
6. execute the rename
7. undo the latest batch if needed

## High-Level Architecture

The application should use a lightweight plugin architecture instead of a single-script implementation.

### Application Layers

#### `app`

Responsible for:

- application startup
- main window creation
- left-side tool navigation
- plugin registration and switching
- shared menu and status area

#### `plugins`

Responsible for:

- one isolated UI and controller per tool
- first plugin is `rename_tool`

#### `core`

Responsible for shared logic:

- drag-and-drop integration
- item list model
- numbering and template rendering
- preview generation
- conflict detection
- safe two-phase rename execution
- undo storage

#### `data`

Responsible for persisted local state:

- last-used rename settings
- latest successful undo batch

## Proposed File Structure

```text
toolbox/
  app/
    __init__.py
    main.py
    shell.py
    plugin_registry.py
  core/
    __init__.py
    dnd_adapter.py
    models.py
    natural_sort.py
    rename_engine.py
    undo_store.py
    settings_store.py
  plugins/
    __init__.py
    rename_tool/
      __init__.py
      controller.py
      view.py
      tree_view.py
      actions.py
  tests/
    test_natural_sort.py
    test_rename_engine.py
    test_undo_store.py
    test_rename_flow.py
```

This is intentionally not a dynamic plugin system. V1 uses internal plugin registration only. That keeps the toolbox extensible without introducing unnecessary runtime complexity.

## UI Design

### Main Window

The main window has two primary regions:

- a left navigation rail for tools
- a right workspace for the selected plugin

V1 only ships with one visible tool entry:

- Batch Rename

Future tools can be added to the navigation without changing the shell structure.

### Batch Rename Workspace

The batch rename screen is divided into four areas:

#### Import Area

Supports:

- drag-and-drop import
- import files by dialog
- import folders by dialog
- clear current list

This area should accept both file paths and folder paths in batch.

#### Rule Panel

Controls:

- start number
- number width
- separator
- naming mode
- sort mode
- remove prefix action
- custom rename template entry

Default values:

- start number: `1`
- number width: `2`
- separator: `-`
- naming mode: `number + original name`
- sort mode: natural sort

#### Result Preview

The preview must be a tree-style result list, not a table.

Rules:

- show only the final generated name
- do not show the original name in the preview list
- folder rows start with a folder icon
- non-folder rows start with a file-type icon
- hierarchy is shown with indentation and connector lines
- status appears at the row edge only when needed

The preview exists to answer one question: "Does the final output structure look correct?"

#### Action Bar

Actions:

- move up
- move down
- indent right
- indent left
- regenerate preview
- execute rename
- undo last batch

## Interaction Model

### Import

Users may:

- drag files and folders into the import area
- open a file picker to import multiple files
- open a folder picker to import multiple folders

Imported items enter a flat ordered list first. Hierarchy is then controlled by the user through indent and outdent actions.

### Sorting

Sorting options:

- natural sort by name
- import order
- modified time
- manual order

Default:

- natural sort

Manual order is supported through drag reorder in the list model and via explicit move up and move down actions.

### Hierarchy Editing

Nested numbering is defined through manual hierarchy editing.

The user changes hierarchy by:

- indenting an item right to become a child of the nearest valid parent above
- outdenting an item left to return it to the parent level above

This hierarchy is a UI data model only. It does not move files into folders. It only changes the generated number path used in the final name.

### Preview Generation

Preview generation runs when:

- items are imported
- sort mode changes
- manual order changes
- item hierarchy changes
- rename rules change
- prefix removal rules change
- custom template changes

Preview must not modify the file system.

## Rename Rules

### Default Naming

Default output pattern:

`{number}{separator}{original_name}`

Example:

- `01-cover`
- `02-index`
- `03-chapter`

### Nested Numbering

Nested numbering uses the visible tree structure.

Example tree:

- `chapter`
- child `image_a`
- child `image_b`
- `appendix`

Generated names:

- `03-chapter`
- `03-01-image_a`
- `03-02-image_b`
- `04-appendix`

Rules:

- each sibling group has its own counter
- child numbering restarts at `1` for each parent
- width applies consistently to all numbering segments in V1

### Prefix Removal

Users can request prefix removal before final name generation.

V1 should support:

- remove leading numeric prefixes such as `01-`, `001_`, `02.`
- remove a custom user-defined prefix pattern

Processing order:

1. derive the base display name
2. optionally remove prefix
3. apply generated number
4. apply final template

### Custom Rename Template

V1 supports a simple custom template mode.

Supported placeholders:

- `{num}`
- `{name}`

Example templates:

- `{num}-{name}`
- `Chapter-{num}-{name}`

If the template is invalid or results in an empty name, the preview row must be marked invalid.

## Data Model

### `RenameItem`

Represents an imported source item before preview:

- `id`
- `path`
- `original_name`
- `is_dir`
- `level`
- `order`

### `RenameRule`

Represents current rename settings:

- `start`
- `width`
- `separator`
- `mode`
- `template`
- `strip_prefix`
- `sort_mode`

### `PreviewItem`

Represents a generated row in preview:

- `id`
- `source_path`
- `target_name`
- `target_path`
- `status`
- `message`

### `UndoBatch`

Represents the most recent successful rename operation:

- `timestamp`
- `entries`

Each entry stores:

- `old_path`
- `new_path`

## Conflict Detection

Preview generation must detect problems before execution.

V1 must detect:

- duplicate target names in the same directory
- empty target names
- invalid characters for the current platform
- existing target path collision
- inaccessible or non-writable target parent

If any row is invalid:

- the row is visually marked
- the reason is shown in status or tooltip text
- execution is disabled

## Rename Execution

The rename engine should use a two-phase strategy to prevent swap and collision issues.

### Phase 1

Rename each selected source path to a unique temporary name inside the same parent directory.

This avoids failures in cases like:

- `A -> B`
- `B -> A`

### Phase 2

Rename each temporary path to its final target path.

Requirements:

- use a deterministic temporary naming scheme
- keep temporary names hidden from the user as an internal detail
- abort on fatal file system errors and report the failing items

## Undo Design

V1 supports undo for the latest successful batch only.

After a successful rename batch:

- write the batch mapping to local storage
- enable the `undo last batch` action

Undo uses the same safe rename strategy in reverse.

Undo behavior:

- if all items are still available, revert the full batch
- if some items are missing or blocked, revert what is possible and report the rest

## Cross-Platform Notes

### UI Toolkit

Use:

- `tkinter`
- `tkinterdnd2`

Reason:

- Tkinter provides a portable base UI
- `tkinterdnd2` fills the gap for reliable drag-and-drop support across macOS and Windows

### File System Concerns

Implementation must account for:

- Windows invalid filename characters
- reserved names on Windows
- case sensitivity differences across file systems
- long path edge cases on Windows

The engine should centralize path validation logic instead of spreading platform checks across the UI.

## Persistence

Persist locally:

- last used rename rule values
- latest undo batch

V1 does not require project-level save files or multiple task history entries.

## Testing Strategy

### Unit Tests

Test:

- natural sort behavior
- numbering generation
- nested numbering generation
- prefix removal
- template rendering
- conflict detection

### Integration Tests

Test:

- two-phase rename execution
- rename swap scenario
- undo latest batch
- partial undo when some paths are missing

### UI Testing

Keep UI tests minimal in V1.

Focus on:

- controller behavior
- action dispatch
- preview regeneration triggers

Avoid heavy end-to-end desktop automation in the first release.

## Risks And Mitigations

### Risk: drag-and-drop behaves differently across platforms

Mitigation:

- wrap all DnD behavior in `core/dnd_adapter.py`
- keep drag input normalized to a common path list format

### Risk: nested numbering becomes confusing if users expect real folder movement

Mitigation:

- make it explicit in the UI that hierarchy changes numbering only
- do not imply any physical move operation

### Risk: undo may become invalid if the user edits files outside the app

Mitigation:

- store only the most recent batch
- validate current paths before undo
- revert what is possible and report failures clearly

## V1 Delivery Scope

The first deliverable should include:

- toolbox shell with internal plugin registration
- batch rename plugin UI
- drag-and-drop import
- manual reorder
- manual indent and outdent hierarchy editing
- natural sort and selectable sort modes
- result-only tree preview
- prefix removal
- custom template support
- conflict detection
- safe two-phase rename execution
- undo last batch
- automated tests for engine and undo logic

## Future Extensions

Potential future tools and additions:

- batch file organization
- format conversion
- image utilities
- rule presets
- rename history browser
- multiple undo batches
- external plugin packages

## Implementation Direction

The implementation should begin with the data model and rename engine, then connect those pieces to the plugin controller and the Tkinter UI.

Recommended order:

1. models and rename rule definitions
2. preview and numbering engine
3. conflict detection
4. two-phase rename executor
5. undo storage and reverse execution
6. plugin controller
7. Tkinter view and tree preview
8. drag-and-drop adapter
9. application shell
