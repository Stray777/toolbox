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

    @classmethod
    def default(cls) -> "RenameRule":
        return cls(
            start=1,
            width=2,
            separator="-",
            mode="default",
            template="{num}-{name}",
            strip_prefix=False,
            sort_mode="natural",
        )


@dataclass(slots=True)
class PreviewItem:
    id: str
    source_path: Path
    target_name: str
    target_path: Path
    is_dir: bool
    level: int
    status: str = "ok"
    message: str = ""

