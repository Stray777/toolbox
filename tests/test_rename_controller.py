from plugins.rename_tool.controller import RenameController


def test_controller_imports_items_and_generates_preview(tmp_path):
    controller = RenameController()
    paths = [tmp_path / "10-file.txt", tmp_path / "2-file.txt"]
    for path in paths:
        path.write_text(path.name, encoding="utf-8")

    controller.import_paths(paths)

    assert [item.target_name for item in controller.preview_items] == [
        "01-2-file.txt",
        "02-10-file.txt",
    ]


def test_controller_indent_updates_nested_numbering(tmp_path):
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
