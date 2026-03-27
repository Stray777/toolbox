import shlex


def normalize_drop_paths(payload):
    cleaned = payload.replace("{", '"').replace("}", '"')
    return [part for part in shlex.split(cleaned) if part]
