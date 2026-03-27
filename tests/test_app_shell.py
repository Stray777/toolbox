from app.plugin_registry import build_default_registry
from app.shell import build_shell


def test_build_shell_accepts_registry_and_selects_first_plugin():
    shell = build_shell(build_default_registry())

    assert shell.active_plugin_id == "rename_tool"
