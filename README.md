# Toolbox

A cross-platform desktop toolbox built with Python and Tkinter. The first tool is a batch rename workflow for ordered file and folder renaming.

## Current Features

- plugin-style toolbox shell
- batch import for files and folders
- drag-and-drop import through `tkinterdnd2`
- natural sort, import order, modified time, and manual order
- move up, move down, indent, and outdent
- result-only tree preview with folder and file icons
- numbered rename patterns such as `01-`, `02-`, `03-01-`
- prefix removal before numbering
- custom rename template support
- duplicate and invalid-name validation
- safe two-phase rename execution
- undo for the latest batch rename

## Run

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python -m app.main
```

## Test

```bash
.venv/bin/python -m pytest -v
```
