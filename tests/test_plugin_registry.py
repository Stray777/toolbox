from app.plugin_registry import build_default_registry


def test_default_registry_exposes_batch_rename_plugin():
    registry = build_default_registry()

    assert [plugin.plugin_id for plugin in registry] == ["rename_tool"]
    assert registry[0].title == "Batch Rename"
