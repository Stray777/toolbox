from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class PluginSpec:
    plugin_id: str
    title: str


def build_default_registry() -> List[PluginSpec]:
    return [PluginSpec(plugin_id="rename_tool", title="Batch Rename")]
