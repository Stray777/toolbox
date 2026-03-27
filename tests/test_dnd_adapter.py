from core.dnd_adapter import normalize_drop_paths


def test_normalize_drop_paths_handles_braced_tk_payload():
    payload = "{/tmp/one file.txt} {/tmp/two.txt}"

    assert normalize_drop_paths(payload) == ["/tmp/one file.txt", "/tmp/two.txt"]
