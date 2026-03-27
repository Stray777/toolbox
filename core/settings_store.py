import json


class JsonSettingsStore:
    def __init__(self, path):
        self.path = path

    def save(self, payload):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self, default=None):
        if not self.path.exists():
            return default
        return json.loads(self.path.read_text(encoding="utf-8"))
