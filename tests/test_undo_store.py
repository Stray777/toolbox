from core.undo_store import FileUndoStore


def test_file_undo_store_round_trips_latest_batch(tmp_path):
    store = FileUndoStore(tmp_path / "undo.json")
    payload = {
        "timestamp": "2026-03-27T10:00:00",
        "entries": [{"old_path": "/tmp/a.txt", "new_path": "/tmp/b.txt"}],
    }

    store.save(payload)

    assert store.load() == payload
