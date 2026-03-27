import re


_SPLIT_PATTERN = re.compile(r"(\d+)")


def natural_sort_key(value: str):
    parts = _SPLIT_PATTERN.split(value.casefold())
    return [int(part) if part.isdigit() else part for part in parts]
